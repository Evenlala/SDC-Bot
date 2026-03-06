# -*- coding: utf-8 -*-
"""
向量嵌入服务
使用 Jina AI 免费嵌入 API
无需 API 密钥，完全免费，支持中文
"""
import os
import json
import hashlib
import math
import httpx
from typing import Dict, List, Optional, Any, Tuple
from loguru import logger


class EmbeddingService:
    """文本嵌入服务 - Jina AI 版"""
    
    def __init__(self, api_key: str = None):
        self.api_url = "https://api.jina.ai/embed"
        self.model = "jina-embeddings-v2-base-zh"  # 中文模型
        self.embedding_dim = 768  # Jina 模型维度
        self.cache = {}
        self.fallback_dim = 512
        logger.info("嵌入服务初始化完成，使用 Jina AI 免费 API")
    
    def get_embedding(self, text: str) -> List[float]:
        """获取文本的嵌入向量"""
        # 检查缓存
        cache_key = text[:100]
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # 调用 Jina AI API（免费，无需密钥）
            payload = {
                "model": self.model,
                "input": text
            }
            
            # 同步调用
            import urllib.request
            import urllib.error
            
            req = urllib.request.Request(
                self.api_url,
                data=json.dumps(payload).encode('utf-8'),
                headers={"Content-Type": "application/json"},
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
                embedding = data["data"][0]["embedding"]
                
                # 缓存结果
                self.cache[cache_key] = embedding
                return embedding
                
        except Exception as e:
            logger.warning(f"Jina API 调用失败: {str(e)}，使用后备方案")
            return self._fallback_embedding(text)
    
    def _fallback_embedding(self, text: str) -> List[float]:
        """后备嵌入方案（简单的哈希编码）"""
        hash_bytes = hashlib.md5(text.encode('utf-8')).digest()
        vector = [float(b) / 255.0 for b in hash_bytes]
        
        # 扩展到目标维度
        extended = vector[:]
        while len(extended) < self.fallback_dim:
            extended.extend(vector[:min(len(vector), self.fallback_dim - len(extended))])
        
        return extended[:self.fallback_dim]
    
    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """批量获取嵌入向量"""
        results = []
        for text in texts:
            try:
                embedding = self.get_embedding(text)
                results.append(embedding)
            except Exception as e:
                logger.warning(f"批量嵌入失败：{str(e)}")
                results.append([0.0] * self.fallback_dim)
        return results
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        if not vec1 or not vec2:
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def clear_cache(self):
        """清空缓存"""
        self.cache = {}


# 单例
_embedding_service = None

def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service