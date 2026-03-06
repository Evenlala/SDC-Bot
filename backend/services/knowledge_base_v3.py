# -*- coding: utf-8 -*-
"""
知识库 V3 - 向量语义搜索版
结合 BM25 + 嵌入向量，实现混合搜索
"""
import os
import json
import hashlib
import math
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from loguru import logger
from datetime import datetime

from .knowledge_base_v2 import KnowledgeBaseV2, BM25
from .embedding_service import get_embedding_service


class KnowledgeBaseV3:
    """
    知识库 V3 - 向量语义搜索版
    
    特性：
    - 向量语义搜索（理解语义相似度）
    - 混合搜索（BM25 + 向量）
    - 同义词扩展
    """
    
    def __init__(self, index_dir: str = None, use_hybrid: bool = True):
        self.index_dir = Path(index_dir) if index_dir else Path(__file__).parent.parent / "knowledge_index"
        self.index_dir.mkdir(exist_ok=True)
        
        self.index_file = self.index_dir / "index.json"
        self.chunks_file = self.index_dir / "chunks.json"
        self.embeddings_file = self.index_dir / "embeddings.json"
        
        self.index = self._load_index()
        self.chunks = self._load_chunks()
        self.embeddings = self._load_embeddings()
        
        # BM25 搜索引擎
        self.bm25 = BM25()
        self._rebuild_bm25()
        
        # 嵌入服务
        self.embedding_service = get_embedding_service()
        
        # 混合搜索开关
        self.use_hybrid = use_hybrid
        
        # 同义词词典
        self.synonyms = self._load_synonyms()
        
        # 是否已建立向量索引
        self.embeddings_built = len(self.embeddings) > 0
        
        logger.info(f"知识库 V3 初始化完成，共 {len(self.chunks)} 个文本块，向量索引：{'已建立' if self.embeddings_built else '未建立'}")
    
    def _load_synonyms(self) -> Dict[str, List[str]]:
        """加载同义词词典 - 增强版"""
        return {
            # 核心术语 - SFAT 相关
            "sfat": ["SFAT", "sfat", "Specie", "仲裁", "证券仲裁法庭", "tribunal", " tribunal"],
            "interlocutory": [
                "interlocutory", "interim", "临时", "中间", "程序性", "程序", 
                "procedural", "ruling", "decision", "preliminary", "preliminary matter",
                "ruling on", "determination on", "costs", "assessment of costs",
                "expunge", "anonymity", "in camera"
            ],
            "application": [
                "applications", "application", "petition", "诉求", "申请", "request", 
                "motion", "appeal", "challenge"
            ],
            "ruling": [
                "ruling", "decision", "判决", "裁决", "order", "determination", 
                "reasons for determination", "reasons"
            ],
            "costs": [
                "costs", "费用", "成本", "诉讼费", "assessment of costs", 
                "costs application", "costs ruling"
            ],
            "witness": [
                "witness", "证人", "证据", "testimony", "statement", 
                "factual witness", "expert witness"
            ],
            "expert": [
                "expert", "专家", "专家证词", "expert testimony", "expert evidence"
            ],
            "evidence": [
                "evidence", "证据", "证据采纳", "admission", "admissibility"
            ],
            # 通用法律术语
            "court": ["tribunal", "法庭", "法院", "司法机关", "judicial"],
            "tribunal": ["court", "法庭", "法院", "裁判所", "judge", "adjudicator"],
            "decision": ["判决", "裁决", "decision", "ruling", "裁断", "judgment", "order"],
            "appeal": ["上诉", "appeals", "申诉", "review"],
            "freeze": ["freeze", "冻结", "资产冻结", "freezing", "asset"],
            "withdrawn": ["withdrawn", "撤回", "撤诉", "withdraw", "撤案"],
            
            # 中文相关
            "经营者": ["经营主体", "企业", "商家", "经营者"],
            "经营主体": ["经营者", "企业", "商家"],
            
            # 文件名模式
            "sfat 2023": ["sfat 2023", "2023", "2023-ruling"],
            "sfat 2022": ["sfat 2022", "2022", "2022-ruling"],
            "sfat 2021": ["sfat 2021", "2021", "2021-ruling"],
        }
    
    def _load_index(self) -> Dict[str, Any]:
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载索引失败：{str(e)}")
        return {}
    
    def _load_chunks(self) -> Dict[str, Any]:
        if self.chunks_file.exists():
            try:
                with open(self.chunks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载文本块失败：{str(e)}")
        return {}
    
    def _load_embeddings(self) -> Dict[str, List[float]]:
        """加载向量索引"""
        if self.embeddings_file.exists():
            try:
                with open(self.embeddings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载向量索引失败：{str(e)}")
        return {}
    
    def _save_embeddings(self):
        """保存向量索引"""
        try:
            with open(self.embeddings_file, 'w', encoding='utf-8') as f:
                json.dump(self.embeddings, f, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存向量索引失败：{str(e)}")
    
    def _rebuild_bm25(self):
        """重建 BM25 索引"""
        if self.chunks:
            documents = [chunk["content"] for chunk in self.chunks.values()]
            self.bm25.fit(documents)
    
    def _expand_query(self, query: str) -> str:
        """扩展查询 - 添加同义词"""
        query_lower = query.lower()
        expanded_terms = []
        
        for term, synonyms in self.synonyms.items():
            if term in query_lower:
                expanded_terms.extend(synonyms)
        
        if expanded_terms:
            return query + " " + " ".join(expanded_terms)
        return query
    
    def build_embeddings_index(self, force: bool = False) -> Dict[str, Any]:
        """
        构建向量索引
        
        Args:
            force: 是否强制重建
        """
        if self.embeddings_built and not force:
            logger.info("向量索引已存在，跳过构建")
            return {"status": "skipped", "message": "向量索引已存在"}
        
        logger.info("开始构建向量索引...")
        
        chunks_list = list(self.chunks.items())
        total = len(chunks_list)
        
        for i, (chunk_id, chunk_data) in enumerate(chunks_list):
            if chunk_id in self.embeddings and not force:
                continue
            
            try:
                # 获取嵌入向量（同步）
                embedding = self.embedding_service.get_embedding(chunk_data["content"])
                self.embeddings[chunk_id] = embedding
                
                # 每 10 条保存一次
                if (i + 1) % 10 == 0:
                    self._save_embeddings()
                    logger.info(f"向量索引构建进度：{i+1}/{total}")
                    
            except Exception as e:
                logger.warning(f"构建向量失败 {chunk_id}：{str(e)}")
        
        # 最终保存
        self._save_embeddings()
        self.embeddings_built = True
        
        logger.info(f"向量索引构建完成，共 {len(self.embeddings)} 个向量")
        
        return {
            "status": "success",
            "total": len(self.embeddings),
        }
    
    def _vector_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """纯向量搜索"""
        if not self.embeddings_built or not self.embeddings:
            return []
        
        try:
            # 获取查询的嵌入向量（同步调用）
            query_embedding = self.embedding_service.get_embedding(query)
        except Exception as e:
            logger.warning(f"获取查询向量失败：{str(e)}")
            return []
        
        # 计算与所有文档的相似度
        scores = []
        for chunk_id, embedding in self.embeddings.items():
            if chunk_id not in self.chunks:
                continue
            
            similarity = self.embedding_service.cosine_similarity(
                query_embedding, embedding
            )
            
            chunk_data = self.chunks[chunk_id]
            scores.append({
                "chunk_id": chunk_id,
                "file_id": chunk_data["file_id"],
                "filename": chunk_data["filename"],
                "content": chunk_data["content"],
                "score": similarity,
                "chunk_index": chunk_data["chunk_index"],
                "search_type": "vector"
            })
        
        # 按相似度排序
        scores.sort(key=lambda x: x["score"], reverse=True)
        
        return scores[:top_k]
    
    def search(self, query: str, top_k: int = 15) -> List[Dict[str, Any]]:
        """混合搜索：BM25 + 增强匹配"""
        
        # Step 1: 扩展查询（同义词）
        expanded_query = self._expand_query(query)
        
        # Step 2: 增强搜索 - 子串匹配 + 模糊匹配
        fuzzy_results = self._fuzzy_search(query)
        
        # Step 3: BM25 搜索
        bm25_results = []
        if self.chunks:
            scores = self.bm25.get_scores(expanded_query)
            for i, score in enumerate(scores):
                if score > 0:
                    chunk_id = list(self.chunks.keys())[i]
                    chunk_data = self.chunks[chunk_id]
                    bm25_results.append({
                        "chunk_id": chunk_id,
                        "file_id": chunk_data["file_id"],
                        "filename": chunk_data["filename"],
                        "content": chunk_data["content"],
                        "score": score,
                        "chunk_index": chunk_data["chunk_index"],
                        "search_type": "bm25"
                    })
        
        # 按 BM25 得分排序
        bm25_results.sort(key=lambda x: x["score"], reverse=True)
        
        # Step 3: 向量搜索（如果已建立索引）
        vector_results = []
        if self.embeddings_built:
            vector_results = self._vector_search(query, top_k * 2)
        
        # Step 4: 合并结果 - BM25 + 向量 + 模糊匹配
        merged = self._reciprocal_rank_fusion_3way(bm25_results, vector_results, fuzzy_results, top_k)
        
        logger.info(f"混合搜索完成：{query} -> {len(merged)} 个结果")
        
        return merged
    def _fuzzy_search(self, query: str, top_k: int = 20) -> List[Dict[str, Any]]:
        """模糊搜索 - 子串匹配 + 文件名匹配"""
        query_lower = query.lower()
        results = []
        
        # 提取查询中的关键词
        query_words = query_lower.split()
        
        for chunk_id, chunk_data in self.chunks.items():
            content = chunk_data["content"].lower()
            filename = chunk_data["filename"].lower()
            
            score = 0
            
            # 1. 文件名匹配（高权重）
            for word in query_words:
                if word in filename:
                    score += 10  # 文件名匹配权重高
                # 部分匹配
                if len(word) > 3:
                    for fname_part in filename.replace('.pdf', '').split():
                        if word in fname_part or fname_part in word:
                            score += 5
            
            # 2. 内容匹配
            for word in query_words:
                if word in content:
                    score += 1
                # 部分词匹配
                if len(word) > 4:
                    words_in_content = content.split()
                    for cw in words_in_content:
                        if len(cw) > 4 and (word in cw or cw in word):
                            score += 0.5
            
            # 3. 特殊模式匹配（年份、文件编号等）
            import re
            # 匹配年份
            years = re.findall(r'20\d{2}', query)
            for year in years:
                if year in content or year in filename:
                    score += 2
            
            # 匹配 SFAT 编号模式（如 2022-4, 2021-1 等）
            sfat_patterns = re.findall(r'sfat[\s\-]?(\d{4}[-\s]?\d+)', query_lower)
            for pattern in sfat_patterns:
                if pattern.replace(' ', '').replace('-', '') in filename.replace(' ', '').replace('-', ''):
                    score += 15
            
            if score > 0:
                results.append({
                    "chunk_id": chunk_id,
                    "file_id": chunk_data["file_id"],
                    "filename": chunk_data["filename"],
                    "content": chunk_data["content"],
                    "score": score,
                    "chunk_index": chunk_data["chunk_index"],
                    "search_type": "fuzzy"
                })
        
        # 按得分排序
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results[:top_k]
    
    def _reciprocal_rank_fusion(self, bm25_results: List, vector_results: List, k: int = 60) -> List:
        """兼容旧接口"""
        return self._reciprocal_rank_fusion_3way(bm25_results, vector_results, [], k)
    
    def _reciprocal_rank_fusion_3way(self, bm25_results: List, vector_results: List, fuzzy_results: List, k: int = 60) -> List:
        """
        使用增强的 RRF 算法合并三种搜索结果
        """
        ranks = {}
        k_bm25 = 60    # BM25 权重
        k_vector = 60  # 向量权重
        k_fuzzy = 20   # 模糊搜索权重（提高优先级）
        
        # 处理 BM25 结果
        for rank, item in enumerate(bm25_results):
            chunk_id = item["chunk_id"]
            score = 1.0 / (rank + k_bm25)
            if chunk_id not in ranks:
                ranks[chunk_id] = {
                    "chunk_id": chunk_id,
                    "file_id": item["file_id"],
                    "filename": item["filename"],
                    "content": item["content"],
                    "score": 0,
                    "chunk_index": item["chunk_index"],
                    "search_types": []
                }
            ranks[chunk_id]["score"] += score
            ranks[chunk_id]["search_types"].append("bm25")
        
        # 处理向量结果
        for rank, item in enumerate(vector_results):
            chunk_id = item["chunk_id"]
            score = 1.0 / (rank + k_vector)
            if chunk_id not in ranks:
                ranks[chunk_id] = {
                    "chunk_id": chunk_id,
                    "file_id": item["file_id"],
                    "filename": item["filename"],
                    "content": item["content"],
                    "score": 0,
                    "chunk_index": item["chunk_index"],
                    "search_types": []
                }
            ranks[chunk_id]["score"] += score
            ranks[chunk_id]["search_types"].append("vector")
        
        # 处理模糊匹配结果
        for rank, item in enumerate(fuzzy_results):
            chunk_id = item["chunk_id"]
            # 使用实际分数的一部分作为 RRF 分数
            score = item["score"] / (rank + k_fuzzy + 1)
            if chunk_id not in ranks:
                ranks[chunk_id] = {
                    "chunk_id": chunk_id,
                    "file_id": item["file_id"],
                    "filename": item["filename"],
                    "content": item["content"],
                    "score": 0,
                    "chunk_index": item["chunk_index"],
                    "search_types": []
                }
            ranks[chunk_id]["score"] += score
            ranks[chunk_id]["search_types"].append("fuzzy")
        
        # 排序并返回 top_k
        merged_list = sorted(ranks.values(), key=lambda x: x["score"], reverse=True)
        
        return merged_list[:k]
    
    def get_context(self, query: str, max_tokens: int = 3000) -> Tuple[str, List[Dict]]:
        """获取问题相关的上下文"""
        search_results = self.search(query, top_k=20)
        
        if not search_results:
            return "", []
        
        context_parts = []
        sources = []
        current_length = 0
        
        for result in search_results:
            content = result["content"]
            
            if current_length + len(content) > max_tokens:
                break
            
            context_parts.append(f"[来源：{result['filename']}]\n{content}")
            sources.append({
                "filename": result["filename"],
                "chunk_index": result["chunk_index"],
                "relevance_score": result["score"],
                "search_type": result.get("search_types", ["bm25"]),
            })
            current_length += len(content)
        
        context_text = "\n\n---\n\n".join(context_parts)
        
        return context_text, sources
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_files": len(self.index),
            "total_chunks": len(self.chunks),
            "total_embeddings": len(self.embeddings),
            "embeddings_ready": self.embeddings_built,
            "files": [
                {
                    "file_id": file_id,
                    "filename": data["filename"],
                    "chunk_count": data["chunk_count"],
                    "created_at": data["created_at"],
                }
                for file_id, data in self.index.items()
            ],
            "version": "v3",
            "search_algorithm": "hybrid (BM25 + Vector)",
        }


# 单例
_knowledge_base_v3 = None

def get_knowledge_base_v3() -> KnowledgeBaseV3:
    global _knowledge_base_v3
    if _knowledge_base_v3 is None:
        _knowledge_base_v3 = KnowledgeBaseV3()
    return _knowledge_base_v3