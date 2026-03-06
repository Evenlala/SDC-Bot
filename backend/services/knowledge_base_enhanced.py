# -*- coding: utf-8 -*-
"""
增强版知识库服务
支持：
- 同义词扩展
- 文件名匹配
- 混合搜索策略
- 案件类型智能识别
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Set
from datetime import datetime

# 同义词词典
SYNONYMS = {
    "court": ["tribunal", "court", "panel"],
    "tribunal": ["tribunal", "court", "panel"],
    "interlocutory": ["interlocutory", "preliminary", "interim", "procedural", "pre-trial"],
    "application": ["application", "request", "motion", "petition"],
    "ruling": ["ruling", "decision", "determination", "judgment", "order"],
    "sfat": ["sfat", "securities and futures appeals tribunal", "tribunal"],
    "sfc": ["sfc", "securities and futures commission", "commission", "regulator"],
    "sanction": ["sanction", "penalty", "punishment", "fine", "disciplinary"],
    "disciplinary": ["disciplinary", "sanction", "penalty", "misconduct"],
    "misconduct": ["misconduct", "violation", "breach", "wrongdoing"],
    "costs": ["costs", "expenses", "fees", "legal costs"],
}

# 案件类型识别规则
CASE_TYPE_RULES = {
    "interlocutory": {
        "filename_keywords": ["ruling", "prelimin", "costs", "decision on costs", "ruling on"],
        "content_keywords": ["interlocutory", "preliminary", "interim", "procedural", "application", "motion"],
        "exclude_patterns": ["determination", "final determination"],
    },
    "ruling": {
        "filename_keywords": ["ruling"],
        "content_keywords": ["ruling", "order", "decision"],
    },
    "determination": {
        "filename_keywords": ["determination"],
        "content_keywords": ["determination", "findings", "conclusion"],
    },
}


def expand_query(query: str) -> Set[str]:
    """扩展查询词，添加同义词"""
    words = set()
    query_lower = query.lower()
    
    for word in query_lower.split():
        word = re.sub(r'[^\w]', '', word)
        if len(word) < 2:
            continue
        words.add(word)
        for key, synonyms in SYNONYMS.items():
            if word == key or word in synonyms:
                words.update(synonyms)
    
    return words


def get_case_type_from_query(query: str) -> List[str]:
    """从查询中识别案件类型"""
    query_lower = query.lower()
    types = []
    
    if "interlocutory" in query_lower:
        types.append("interlocutory")
    if "ruling" in query_lower:
        types.append("ruling")
    if "determination" in query_lower:
        types.append("determination")
    
    return types


def search_enhanced(knowledge_base, query: str, top_k: int = 15) -> List[Dict]:
    """增强版搜索"""
    expanded_terms = expand_query(query)
    query_lower = query.lower()
    original_terms = [t for t in query_lower.split() if len(t) > 1]
    
    # 识别案件类型
    case_types = get_case_type_from_query(query)
    
    # 提取年份
    year_match = re.search(r'\b(20\d{2})\b', query)
    target_year = year_match.group(1) if year_match else None
    
    # 特殊检测："all"查询 - 需要更全面的结果
    is_list_all_query = any(word in query_lower for word in ["all", "identify all", "list all", "find all"])
    
    scored_chunks = []
    
    for chunk_id, chunk_data in knowledge_base.chunks.items():
        content = chunk_data["content"].lower()
        filename = chunk_data["filename"].lower()
        
        score = 0
        matched_terms = []
        
        # 1. 原始查询词匹配
        for term in original_terms:
            if term in content:
                score += 2
                matched_terms.append(term)
        
        # 2. 扩展词匹配
        for term in expanded_terms:
            if term in content and term not in original_terms:
                score += 1
        
        # 3. 完整短语匹配
        if query_lower in content:
            score += 10
        
        # 4. 文件名匹配
        for term in original_terms:
            if term in filename:
                score += 3
        
        # 5. 年份匹配
        if target_year:
            if target_year in filename:
                score += 8# 文件名年份权重更高
            if target_year in content[:500]:
                score += 3
        
        # 6. 案件类型匹配
        for case_type in case_types:
            rules = CASE_TYPE_RULES.get(case_type, {})
            
            # 文件名关键词匹配
            for kw in rules.get("filename_keywords", []):
                if kw in filename:
                    score += 5
            
            # 内容关键词匹配
            for kw in rules.get("content_keywords", []):
                if kw in content:
                    score += 2
        
        # 7. 特殊规则：interlocutory查询
        if "interlocutory" in query_lower:
            # 文件名包含ruling且不是determination
            if "ruling" in filename and "determination" not in filename:
                score += 6
            # 文件名包含costs
            if "costs" in filename:
                score += 4
            # 文件名包含prelimin
            if "prelimin" in filename:
                score += 6
        
        # 8. SFAT相关文件加分
        if "sfat" in query_lower or "ruling" in query_lower:
            if "sfat" in filename or "sfat" in content[:200]:
                score += 3
        
        if score > 0:
            scored_chunks.append({
                "chunk_id": chunk_id,
                "file_id": chunk_data["file_id"],
                "filename": chunk_data["filename"],
                "content": chunk_data["content"],
                "score": score,
                "matched_terms": matched_terms,
                "chunk_index": chunk_data["chunk_index"],
            })
    
    # 按得分排序
    scored_chunks.sort(key=lambda x: x["score"], reverse=True)
    
    # 对于"all"类型的查询，保留更多块（每个文件最多3块）
    # 对于普通查询，每个文件只保留最高分的块
    results = []
    seen_files = {}  # filename -> count
    
    max_chunks_per_file = 5 if is_list_all_query else 3
    
    for chunk in scored_chunks:
        if len(results) >= top_k:
            break
        filename = chunk["filename"]
        count = seen_files.get(filename, 0)
        if count < max_chunks_per_file:
            results.append(chunk)
            seen_files[filename] = count + 1
    
    return results


def get_context_enhanced(knowledge_base, query: str, max_tokens: int = 8000) -> Tuple[str, List[Dict]]:
    """获取增强版上下文"""
    results = search_enhanced(knowledge_base, query, top_k=30)
    
    if not results:
        return "", []
    
    context_parts = []
    sources = []
    current_length = 0
    
    for result in results:
        content = result["content"]
        if current_length + len(content) > max_tokens:
            break
        context_parts.append(f"[来源：{result['filename']}]\n{content}")
        sources.append({
            "filename": result["filename"],
            "chunk_index": result["chunk_index"],
            "relevance_score": result["score"],
        })
        current_length += len(content)
    
    context_text = "\n\n---\n\n".join(context_parts)
    return context_text, sources