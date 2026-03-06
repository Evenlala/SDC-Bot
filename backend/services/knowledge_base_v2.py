# -*- coding: utf-8 -*-
"""
知识库服务 V2 - 增强版
使用 BM25 算法提升搜索准确率
"""
import os
import json
import hashlib
import math
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from loguru import logger
from datetime import datetime


class BM25:
    """BM25 搜索引擎"""
    
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus = []
        self.corpus_size = 0
        self.avgdl = 0
        self.doc_len = []
        self.doc_freqs = []  # 每个文档的词频
        self.idf = {}  # 逆文档频率
        self.doc_tokens = []  # 分词后的文档
    
    def fit(self, documents: List[str]):
        """构建索引"""
        self.corpus = documents
        self.corpus_size = len(documents)
        
        if self.corpus_size == 0:
            return
        
        # 分词（简单按空格分词，可替换为更好的分词器）
        self.doc_tokens = [doc.lower().split() for doc in documents]
        
        # 文档长度
        self.doc_len = [len(tokens) for tokens in self.doc_tokens]
        self.avgdl = sum(self.doc_len) / self.corpus_size if self.corpus_size > 0 else 0
        
        # 计算 IDF
        df = {}
        for tokens in self.doc_tokens:
            for token in set(tokens):
                df[token] = df.get(token, 0) + 1
        
        # 计算 IDF（使用平滑处理）
        for token, freq in df.items():
            self.idf[token] = math.log((self.corpus_size - freq + 0.5) / (freq + 0.5) + 1)
    
    def get_scores(self, query: str) -> List[float]:
        """获取查询对所有文档的 BM25 得分"""
        query_tokens = query.lower().split()
        scores = [0.0] * self.corpus_size
        
        for i, tokens in enumerate(self.doc_tokens):
            if not tokens:
                continue
            
            doc_len = self.doc_len[i]
            doc_freqs = {}
            for token in tokens:
                doc_freqs[token] = doc_freqs.get(token, 0) + 1
            
            for token in query_tokens:
                if token not in self.idf:
                    continue
                
                freq = doc_freqs.get(token, 0)
                idf = self.idf[token]
                
                # BM25 公式
                score = idf * (freq * (self.k1 + 1)) / (freq + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl))
                scores[i] += score
        
        return scores


class KnowledgeBaseV2:
    """
    知识库 V2 - 增强版
    
    改进：
    - BM25 算法替代简单关键词匹配
    - 同义词扩展
    - 更好的文本分块策略
    """
    
    def __init__(self, index_dir: str = None):
        self.index_dir = Path(index_dir) if index_dir else Path(__file__).parent.parent / "knowledge_index"
        self.index_dir.mkdir(exist_ok=True)
        
        self.index_file = self.index_dir / "index.json"
        self.chunks_file = self.index_dir / "chunks.json"
        
        self.index = self._load_index()
        self.chunks = self._load_chunks()
        
        # 初始化 BM25
        self.bm25 = BM25()
        self._rebuild_bm25()
        
        # 同义词词典
        self.synonyms = self._load_synonyms()
        
        logger.info(f"知识库 V2 初始化完成，共 {len(self.chunks)} 个文本块")
    
    def _load_synonyms(self) -> Dict[str, List[str]]:
        """加载同义词词典"""
        return {
            "court": ["tribunal", "法庭", "法院", "司法机关"],
            "tribunal": ["court", "法庭", "法院", "裁判所"],
            "application": ["申请", "applications", "petition"],
            "interlocutory": ["中间", "中间程序", "临时"],
            "sfat": ["SFAT", "sfat", "Specie"],
            "decision": ["判决", "裁决", "decision", "ruling"],
            "appeal": ["上诉", "appeals", "申诉"],
        }
    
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
    
    def _rebuild_bm25(self):
        """重建 BM25 索引"""
        if self.chunks:
            documents = [chunk["content"] for chunk in self.chunks.values()]
            self.bm25.fit(documents)
    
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
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """使用 BM25 搜索"""
        # 扩展查询（同义词）
        expanded_query = self._expand_query(query)
        
        # BM25 评分
        scores = self.bm25.get_scores(expanded_query)
        
        # 按得分排序
        indexed_scores = [(i, score) for i, score in enumerate(scores)]
        indexed_scores.sort(key=lambda x: x[1], reverse=True)
        
        # 获取 top_k 结果
        results = []
        for idx, score in indexed_scores[:top_k]:
            if score > 0:
                chunk_id = list(self.chunks.keys())[idx]
                chunk_data = self.chunks[chunk_id]
                results.append({
                    "chunk_id": chunk_id,
                    "file_id": chunk_data["file_id"],
                    "filename": chunk_data["filename"],
                    "content": chunk_data["content"],
                    "score": score,
                    "chunk_index": chunk_data["chunk_index"],
                })
        
        logger.info(f"BM25 搜索完成：{query} -> {len(results)} 个结果")
        return results
    
    def get_context(self, query: str, max_tokens: int = 3000) -> Tuple[str, List[Dict]]:
        """获取问题相关的上下文"""
        search_results = self.search(query, top_k=10)
        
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
            })
            current_length += len(content)
        
        context_text = "\n\n---\n\n".join(context_parts)
        
        return context_text, sources
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_files": len(self.index),
            "total_chunks": len(self.chunks),
            "files": [
                {
                    "file_id": file_id,
                    "filename": data["filename"],
                    "chunk_count": data["chunk_count"],
                    "created_at": data["created_at"],
                }
                for file_id, data in self.index.items()
            ],
            "version": "v2",
            "search_algorithm": "BM25",
        }


# 单例
_knowledge_base_v2 = None

def get_knowledge_base_v2() -> KnowledgeBaseV2:
    global _knowledge_base_v2
    if _knowledge_base_v2 is None:
        _knowledge_base_v2 = KnowledgeBaseV2()
    return _knowledge_base_v2