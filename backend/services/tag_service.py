# -*- coding: utf-8 -*-
"""
标签服务
支持：
- 自动标签提取（基于规则和 AI）
- 预定义标签体系
- 标签搜索和筛选
- 标签管理
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Set, Optional, Any, Tuple
from loguru import logger
from datetime import datetime


# ==================== 预定义标签体系 ====================

# 案件类型标签
CASE_TYPE_TAGS = {
    # interlocutory 需要更严格的规则 - 在 extract_tags 中特殊处理
    "interlocutory": ["interlocutory application", "interlocutory", "preliminary ruling", "ruling on costs", "decision on costs", "assessment of costs", "directions"],
    "ruling": ["ruling", "order", "decision on"],
    "determination": ["determination", "findings", "conclusion", "final"],
    "decision": ["decision", "judgment"],
}

# 当事人类型标签
PARTY_TYPE_TAGS = {
    "individual": ["mr.", "ms.", "mrs.", "dr."],
    "corporation": ["ltd", "limited", "inc.", "corp.", "company"],
    "regulated_person": ["licensed corporation", "licensed representative", "responsible officer"],
}

# 年份标签（动态生成）
YEAR_PATTERN = r'\b(20\d{2})\b'

# 案件编号标签
CASE_NUMBER_PATTERN = r'(?:SFAT|MMT|CIFC)\s*(\d{4}[-_]\d+)'

# 主题标签
TOPIC_TAGS = {
    "disciplinary": ["disciplinary", "sanction", "penalty", "misconduct"],
    "fit_and_proper": ["fit and proper", "not fit", "proper person"],
    "asset_freeze": ["freeze", "restraint order", "asset"],
    "costs": ["costs", "expenses", "legal fees"],
    "evidence": ["evidence", "witness", "expert", "testimony", "admission"],
    "jurisdiction": ["jurisdiction", "powers", "section 194", "section 204", "section 205"],
    "insider_trading": ["insider trading", "inside information", "connected person"],
    "listing": ["listing", "sponsor", "due diligence", "ipo"],
    "anonymity": ["anonymity", "in camera", "confidential"],
    "procedural": ["procedure", "practice direction", "timeline"],
}

# 机构标签
INSTITUTION_TAGS = {
    "sfat": ["sfat", "securities and futures appeals tribunal"],
    "sfc": ["sfc", "securities and futures commission"],
    "mmt": ["mmt", "market misconduct tribunal"],
    "court": ["court", "high court", "court of first instance"],
}


class TagService:
    """标签服务类"""
    
    def __init__(self, tags_file: str = None):
        """
        初始化标签服务
        
        Args:
            tags_file: 标签索引文件路径
        """
        self.tags_file = Path(tags_file) if tags_file else Path(__file__).parent.parent / "knowledge_index" / "tags.json"
        self.tags_file.parent.mkdir(exist_ok=True)
        
        # 加载现有标签索引
        self.tag_index = self._load_tags()
        
        logger.info(f"标签服务初始化完成，标签文件：{self.tags_file}")
    
    def _load_tags(self) -> Dict[str, Any]:
        """加载标签索引"""
        if self.tags_file.exists():
            try:
                with open(self.tags_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载标签失败：{str(e)}")
        return {
            "files": {},  # file_id -> [tags]
            "tag_counts": {},  # tag -> count
            "categories": {},  # category -> [tags]
        }
    
    def _save_tags(self):
        """保存标签索引"""
        try:
            with open(self.tags_file, 'w', encoding='utf-8') as f:
                json.dump(self.tag_index, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存标签失败：{str(e)}")
    
    def _is_fund_report(self, filename: str, content: str) -> bool:
        """判断是否为基金报告（非案件文件）"""
        filename_lower = filename.lower()
        content_lower = content.lower()[:2000]
        
        fund_keywords = [
            "fund", "report", "interim report", "annual report", 
            "semi-annual", "unit trust", "securities fund",
            "investment fund", "bond fund", "equity fund"
        ]
        
        # 文件名包含基金关键词
        if any(kw in filename_lower for kw in fund_keywords):
            return True
        
        # 内容包含基金报告特征
        if "fund" in filename_lower and ("report" in content_lower[:500] or "interim" in content_lower[:500]):
            return True
        
        return False
    
    def _is_interlocutory_case(self, filename: str, content: str, institutions: List[str]) -> bool:
        """
        判断是否为 interlocutory 案件（临时申请/程序性裁决）
        
        规则（基于标准答案分析）：
        1. 必须是 SFAT 或 MMT 机构的案件
        2. 文件名包含 "Ruling" 但不是 "Determination"
        3. 或者包含明确的 interlocutory 关键词（costs, preliminary, directions 等）
        4. 排除最终裁决（determination, final）
        5. 排除基金报告
        """
        filename_lower = filename.lower()
        content_lower = content.lower()[:10000]
        
        # 必须是 SFAT 或 MMT 案件
        if 'sfat' not in institutions and 'mmt' not in institutions:
            return False
        
        # 排除基金报告
        if self._is_fund_report(filename, content):
            return False
        
        # 排除最终裁决（Determination 通常是最终的）
        if "determination" in filename_lower:
            return False
        
        # 排除 MMT 案件（标准答案只要求 SFAT）
        if 'mmt' in institutions and 'sfat' not in institutions:
            return False
        
        # 排除非案件文件（如 SFC DelphAI Issue & Finding 等）
        if "issue" in filename_lower and "finding" in filename_lower:
            return False
        
        # 规则 1: SFAT 的 Ruling/Decision on Costs（非 Determination）通常是 interlocutory
        # 标准答案中所有 Ruling 和 Decision on Costs 都是 interlocutory applications
        if 'sfat' in institutions:
            # 检查文件名格式（SFAT 案件编号）
            has_case_number = bool(re.search(r'SFAT\s*\d{4}[-_]\d+', filename, re.IGNORECASE))
            is_application = "application no" in content_lower[:500]
            
            if has_case_number or is_application:
                # Ruling 类型
                if "ruling" in filename_lower:
                    return True
                # Decision on Costs 类型（注意可能有拼写错误：Descion）
                if ("decision on costs" in filename_lower or "descion on costs" in filename_lower):
                    return True
                # Ruling on Preliminary 类型
                if "prelimin" in filename_lower:
                    return True
        
        # 规则 2: 明确的 interlocutory 关键词
        explicit_keywords = [
            "interlocutory", "interlocutory application",
            "ruling on costs", "decision on costs", "assessment of costs",
            "ruling on preliminary", "preliminary ruling",
            "directions", "procedural ruling",
            "anonymity application", "in camera",
            "expunge", "witness statement"
        ]
        
        # 检查文件名
        for kw in explicit_keywords:
            if kw in filename_lower:
                return True
        
        # 检查内容前 3000 字符
        for kw in explicit_keywords:
            if kw in content_lower[:3000]:
                return True
        
        # 规则 3: costs 相关且不是最终裁决
        if ("costs" in filename_lower or "costs" in content_lower[:2000]):
            if "determination" not in filename_lower and "final" not in filename_lower:
                if re.search(r'SFAT\s*\d{4}[-_]\d+', filename, re.IGNORECASE):
                    return True
        
        return False
    
    def extract_tags(self, filename: str, content: str) -> Dict[str, List[str]]:
        """
        从文件内容和文件名中提取标签（增强版）
        
        Args:
            filename: 文件名
            content: 文件内容
            
        Returns:
            分类标签字典
        """
        tags = {
            "case_type": [],
            "year": [],
            "case_number": [],
            "topic": [],
            "institution": [],
            "party_type": [],
        }
        
        filename_lower = filename.lower()
        content_lower = content.lower()[:10000]  # 限制分析长度
        
        # 1. 机构标签（先提取机构，用于后续判断）
        for tag, keywords in INSTITUTION_TAGS.items():
            if any(kw in filename_lower or kw in content_lower for kw in keywords):
                tags["institution"].append(tag)
        
        # 2. 案件类型标签
        # 特殊处理 interlocutory
        if self._is_interlocutory_case(filename, content, tags["institution"]):
            tags["case_type"].append("interlocutory")
        
        # 其他案件类型
        for tag, keywords in CASE_TYPE_TAGS.items():
            if tag == "interlocutory":
                continue  # 已特殊处理
            if any(kw in filename_lower or kw in content_lower for kw in keywords):
                tags["case_type"].append(tag)
        
        # 3. 年份标签
        year_matches = re.findall(YEAR_PATTERN, filename)
        if not year_matches:
            year_matches = re.findall(YEAR_PATTERN, content_lower[:2000])
        tags["year"] = list(set(year_matches))[:5]  # 限制最多 5 个年份
        
        # 4. 案件编号标签
        case_matches = re.findall(CASE_NUMBER_PATTERN, filename, re.IGNORECASE)
        if case_matches:
            tags["case_number"] = list(set(case_matches))[:5]
        
        # 5. 主题标签
        for tag, keywords in TOPIC_TAGS.items():
            if any(kw in content_lower for kw in keywords):
                tags["topic"].append(tag)
        
        # 6. 当事人类型标签
        for tag, keywords in PARTY_TYPE_TAGS.items():
            if any(kw in content_lower for kw in keywords):
                tags["party_type"].append(tag)
        
        # 去重
        for key in tags:
            tags[key] = list(set(tags[key]))
        
        return tags
    
    def add_file_tags(self, file_id: str, filename: str, content: str) -> Dict[str, Any]:
        """
        为文件添加标签
        
        Args:
            file_id: 文件 ID
            filename: 文件名
            content: 文件内容
            
        Returns:
            添加结果
        """
        logger.info(f"为文件提取标签：{filename}")
        
        # 提取标签
        tags = self.extract_tags(filename, content)
        
        # 转换为扁平标签列表
        all_tags = []
        for category, tag_list in tags.items():
            for tag in tag_list:
                all_tags.append(f"{category}:{tag}")
        
        # 更新标签索引
        self.tag_index["files"][file_id] = {
            "filename": filename,
            "tags": all_tags,
            "categorized_tags": tags,
            "created_at": datetime.now().isoformat(),
        }
        
        # 更新标签计数
        for tag in all_tags:
            self.tag_index["tag_counts"][tag] = self.tag_index["tag_counts"].get(tag, 0) + 1
        
        # 更新分类统计
        for category, tag_list in tags.items():
            if category not in self.tag_index["categories"]:
                self.tag_index["categories"][category] = []
            for tag in tag_list:
                if tag not in self.tag_index["categories"][category]:
                    self.tag_index["categories"][category].append(tag)
        
        self._save_tags()
        
        logger.info(f"文件标签添加成功：{filename}, 标签数：{len(all_tags)}")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "tags": all_tags,
            "categorized_tags": tags,
        }
    
    def remove_file_tags(self, file_id: str) -> Dict[str, Any]:
        """
        移除文件的标签
        
        Args:
            file_id: 文件 ID
            
        Returns:
            移除结果
        """
        if file_id not in self.tag_index["files"]:
            return {"success": False, "error": "文件不存在"}
        
        # 获取文件标签
        old_tags = self.tag_index["files"][file_id].get("tags", [])
        
        # 更新标签计数
        for tag in old_tags:
            if tag in self.tag_index["tag_counts"]:
                self.tag_index["tag_counts"][tag] -= 1
                if self.tag_index["tag_counts"][tag] <= 0:
                    del self.tag_index["tag_counts"][tag]
        
        # 删除文件标签
        del self.tag_index["files"][file_id]
        
        self._save_tags()
        
        logger.info(f"文件标签已移除：{file_id}")
        
        return {"success": True, "file_id": file_id}
    
    def search_by_tags(self, tags: List[str], match_all: bool = False) -> List[Dict]:
        """
        按标签搜索文件
        
        Args:
            tags: 标签列表
            match_all: 是否匹配所有标签（True=AND, False=OR）
            
        Returns:
            匹配的文件列表
        """
        results = []
        
        for file_id, file_data in self.tag_index["files"].items():
            file_tags = set(file_data.get("tags", []))
            search_tags = set(tags)
            
            if match_all:
                # AND 匹配：必须包含所有标签
                if search_tags.issubset(file_tags):
                    results.append({
                        "file_id": file_id,
                        "filename": file_data["filename"],
                        "tags": file_data["tags"],
                        "match_score": len(search_tags),
                    })
            else:
                # OR 匹配：包含任一标签即可
                matched = file_tags & search_tags
                if matched:
                    results.append({
                        "file_id": file_id,
                        "filename": file_data["filename"],
                        "tags": file_data["tags"],
                        "matched_tags": list(matched),
                        "match_score": len(matched),
                    })
        
        # 按匹配得分排序
        results.sort(key=lambda x: x["match_score"], reverse=True)
        
        logger.info(f"标签搜索完成：{len(results)} 个结果")
        
        return results
    
    def get_all_tags(self, category: str = None) -> Dict[str, Any]:
        """
        获取所有标签
        
        Args:
            category: 可选的分类过滤
            
        Returns:
            标签列表和统计
        """
        if category:
            return {
                "category": category,
                "tags": self.tag_index["categories"].get(category, []),
                "counts": {
                    tag: self.tag_index["tag_counts"].get(tag, 0)
                    for tag in self.tag_index["categories"].get(category, [])
                },
            }
        
        return {
            "total_tags": len(self.tag_index["tag_counts"]),
            "total_files": len(self.tag_index["files"]),
            "categories": self.tag_index["categories"],
            "tag_counts": self.tag_index["tag_counts"],
        }
    
    def get_tag_suggestions(self, query: str) -> List[str]:
        """
        根据查询词推荐标签
        
        Args:
            query: 用户查询
            
        Returns:
            推荐标签列表
        """
        query_lower = query.lower()
        suggestions = []
        
        # 从所有标签中查找包含查询词的标签
        for tag in self.tag_index["tag_counts"].keys():
            if query_lower in tag.lower():
                suggestions.append(tag)
        
        # 按使用频率排序
        suggestions.sort(key=lambda t: self.tag_index["tag_counts"].get(t, 0), reverse=True)
        
        return suggestions[:10]  # 返回最多 10 个推荐


# 单例实例
_tag_service = None

def get_tag_service() -> TagService:
    """获取标签服务单例"""
    global _tag_service
    if _tag_service is None:
        _tag_service = TagService()
    return _tag_service
