# -*- coding: utf-8 -*-
"""
知识库服务
支持：
- 文件内容索引
- 语义搜索
- 基于知识库的精准问答
"""
import os
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from loguru import logger
from datetime import datetime


class KnowledgeBase:
    """
    知识库类
    
    功能：
    - 上传文件时自动建立索引
    - 支持语义搜索（关键词匹配 + 向量相似度）
    - 基于检索结果生成精准答案
    """
    
    def __init__(self, index_dir: str = None):
        """
        初始化知识库
        
        Args:
            index_dir: 索引存储目录
        """
        self.index_dir = Path(index_dir) if index_dir else Path(__file__).parent.parent / "knowledge_index"
        self.index_dir.mkdir(exist_ok=True)
        
        # 索引文件路径
        self.index_file = self.index_dir / "index.json"
        self.chunks_file = self.index_dir / "chunks.json"
        
        # 加载现有索引
        self.index = self._load_index()
        self.chunks = self._load_chunks()
        
        logger.info(f"知识库初始化完成，索引目录：{self.index_dir}")
        logger.info(f"已加载 {len(self.index)} 个文件索引，{len(self.chunks)} 个文本块")
    
    def _load_index(self) -> Dict[str, Any]:
        """加载文件索引"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载索引失败：{str(e)}")
        return {}
    
    def _load_chunks(self) -> Dict[str, Any]:
        """加载文本块索引"""
        if self.chunks_file.exists():
            try:
                with open(self.chunks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载文本块失败：{str(e)}")
        return {}
    
    def _save_index(self):
        """保存文件索引"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.index, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存索引失败：{str(e)}")
    
    def _save_chunks(self):
        """保存文本块索引"""
        try:
            with open(self.chunks_file, 'w', encoding='utf-8') as f:
                json.dump(self.chunks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存文本块失败：{str(e)}")
    
    def _generate_chunk_id(self, file_id: str, chunk_index: int) -> str:
        """生成文本块 ID"""
        return f"{file_id}_chunk_{chunk_index}"
    
    def _split_into_chunks(self, content: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        将内容分割成文本块
        
        Args:
            content: 文件内容
            chunk_size: 每个文本块的大小（字符数）
            overlap: 块之间的重叠字符数
            
        Returns:
            文本块列表
        """
        chunks = []
        start = 0
        content_length = len(content)
        
        while start < content_length:
            end = start + chunk_size
            
            # 如果不是最后一块，尝试在句子或段落边界处切断
            if end < content_length:
                # 优先在换行处切断
                newline_pos = content.rfind('\n', start, end)
                if newline_pos > start + chunk_size // 2:
                    end = newline_pos + 1
                
                # 其次在句号处切断
                if end == start + chunk_size:
                    period_pos = content.rfind('.', start, end)
                    if period_pos > start + chunk_size // 2:
                        end = period_pos + 1
            
            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap if end < content_length else content_length
        
        return chunks if chunks else [content]
    
    def add_file(self, file_id: str, filename: str, content: str, metadata: Dict = None) -> Dict[str, Any]:
        """
        添加文件到知识库
        
        Args:
            file_id: 文件唯一 ID
            filename: 文件名
            content: 文件内容
            metadata: 元数据
            
        Returns:
            添加结果
        """
        logger.info(f"添加文件到知识库：{filename}")
        
        # 生成文件哈希（用于检测重复）
        content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
        
        # 检查是否已存在
        if file_id in self.index:
            logger.warning(f"文件已存在，更新索引：{filename}")
            # 删除旧的文本块
            old_chunks = self.index[file_id].get('chunks', [])
            for chunk_id in old_chunks:
                self.chunks.pop(chunk_id, None)
        
        # 分割内容
        chunks = self._split_into_chunks(content)
        chunk_ids = []
        
        # 创建文本块索引
        for i, chunk in enumerate(chunks):
            chunk_id = self._generate_chunk_id(file_id, i)
            chunk_ids.append(chunk_id)
            
            self.chunks[chunk_id] = {
                "file_id": file_id,
                "filename": filename,
                "content": chunk,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "created_at": datetime.now().isoformat(),
            }
        
        # 更新文件索引
        self.index[file_id] = {
            "filename": filename,
            "content_hash": content_hash,
            "chunk_count": len(chunks),
            "chunks": chunk_ids,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        
        # 保存索引
        self._save_index()
        self._save_chunks()
        
        logger.info(f"文件索引创建成功：{filename}, 文本块数：{len(chunks)}")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "chunk_count": len(chunks),
        }
    
    def remove_file(self, file_id: str) -> Dict[str, Any]:
        """
        从知识库移除文件
        
        Args:
            file_id: 文件 ID
            
        Returns:
            移除结果
        """
        if file_id not in self.index:
            return {"success": False, "error": "文件不存在"}
        
        # 删除相关文本块
        chunk_ids = self.index[file_id].get('chunks', [])
        for chunk_id in chunk_ids:
            self.chunks.pop(chunk_id, None)
        
        # 删除文件索引
        self.index.pop(file_id, None)
        
        # 保存
        self._save_index()
        self._save_chunks()
        
        logger.info(f"文件已从知识库移除：{file_id}")
        
        return {"success": True, "file_id": file_id}
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        搜索知识库
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            
        Returns:
            匹配的文本块列表
        """
        logger.info(f"搜索知识库：{query}, top_k={top_k}")
        
        # 关键词匹配评分
        query_terms = query.lower().split()
        query_terms = [t for t in query_terms if len(t) > 1]  # 过滤单字符
        
        scored_chunks = []
        
        for chunk_id, chunk_data in self.chunks.items():
            content = chunk_data["content"].lower()
            
            # 计算匹配得分
            score = 0
            matched_terms = []
            
            for term in query_terms:
                if term in content:
                    score += 1
                    matched_terms.append(term)
            
            # 完整短语匹配加分
            if query.lower() in content:
                score += 5
            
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
        
        # 返回 top_k
        results = scored_chunks[:top_k]
        
        logger.info(f"搜索完成，找到 {len(results)} 个相关结果")
        
        return results
    
    def get_context(self, query: str, max_tokens: int = 3000) -> Tuple[str, List[Dict]]:
        """
        获取问题相关的上下文
        
        Args:
            query: 用户问题
            max_tokens: 最大 token 数（粗略按字符计算）
            
        Returns:
            (上下文文本，引用来源列表)
        """
        search_results = self.search(query, top_k=10)
        
        if not search_results:
            return "", []
        
        context_parts = []
        sources = []
        current_length = 0
        
        for result in search_results:
            content = result["content"]
            
            # 检查是否超出长度限制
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
        """获取知识库统计信息"""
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
        }
    
    def clear(self):
        """清空知识库"""
        self.index = {}
        self.chunks = {}
        self._save_index()
        self._save_chunks()
        logger.info("知识库已清空")


# 单例实例
_knowledge_base = None

def get_knowledge_base() -> KnowledgeBase:
    """获取知识库单例"""
    global _knowledge_base
    if _knowledge_base is None:
        _knowledge_base = KnowledgeBase()
    return _knowledge_base
