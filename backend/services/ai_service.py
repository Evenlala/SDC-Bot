# -*- coding: utf-8 -*-
"""
AI 服务模块（支持DeepSeek）
"""
import os
import json
import httpx
from typing import Dict, Any, Optional, List
from loguru import logger

from .knowledge_base import get_knowledge_base
from .knowledge_base_enhanced import get_context_enhanced


class AIService:
    """AI 服务类- 支持DeepSeek"""
    
    def __init__(self, api_key: Optional[str] = None):
        """初始化 AI 服务"""
        self.active_model = os.getenv("ACTIVE_MODEL", "deepseek").lower()
        self.api_key = api_key
        self.initialized = False
        
        # 知识库
        self.knowledge_base = get_knowledge_base()
        
        # 配置模型
        self._setup_model()
        
        if self.initialized:
            logger.info(f"AI 服务初始化完成，模型：{self.model_name}")
        else:
            logger.warning("AI 服务未配置，将使用基础模式")
    
    def _setup_model(self):
        """根据配置设置模型"""
        if self.active_model == "deepseek":
            self._setup_deepseek()
        elif self.active_model == "groq":
            self._setup_groq()
        elif self.active_model == "ollama":
            self._setup_ollama()
        else:
            self._setup_deepseek()
    
    def _setup_deepseek(self):
        """配置 DeepSeek"""
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.api_url = f"{base_url}/v1/chat/completions"
        
        if self.api_key:
            self.initialized = True
            logger.info(f"DeepSeek 模型配置完成: {self.model_name}")
        else:
            logger.warning("DeepSeek API Key未配置")
    
    def _setup_groq(self):
        """配置 Groq"""
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        if self.api_key and self.api_key != "your_groq_api_key_here":
            self.initialized = True
    
    def _setup_ollama(self):
        """配置 Ollama"""
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model_name = os.getenv("OLLAMA_MODEL", "llama3.2")
        self.api_url = f"{self.base_url}/api/chat"
        
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                self.initialized = True
        except:
            pass
    
    async def answer_from_knowledge_base(self, question: str) -> Dict[str, Any]:
        """基于知识库回答问题"""
        logger.info(f"收到知识库问答请求：{question}")
        
        try:
            # 使用增强版搜索获取上下文
            context, sources = get_context_enhanced(self.knowledge_base, question, max_tokens=5000)
            
            if not context:
                return {
                    "success": True,
                    "answer": "抱歉，知识库中没有找到与您的问题相关的内容。请先上传相关文件。",
                    "sources": [],
                    "from_knowledge_base": True,
                }
            
            # 调用 AI 生成答案
            if self.initialized:
                try:
                    answer = await self._generate_answer(question, context)
                except Exception as api_error:
                    logger.error(f"AI API 调用失败：{str(api_error)}")
                    answer = self._fallback_answer(question, context)
            else:
                answer = self._fallback_answer(question, context)
            
            return {
                "success": True,
                "answer": answer,
                "sources": sources,
                "from_knowledge_base": True,
            }
            
        except Exception as e:
            logger.error(f"知识库问答失败：{str(e)}")
            return {
                "success": True,
                "answer": f"抱歉，处理问题时遇到错误：{str(e)}",
                "sources": [],
                "from_knowledge_base": True,
            }
    
    async def _generate_answer(self, question: str, context: str) -> str:
        """调用AI生成答案"""
        prompt = f"""You are a legal research assistant specializing in Hong Kong securities law and SFAT (Securities and Futures Appeals Tribunal) cases.

## Knowledge Base Content
{context}

## Question
{question}

## Instructions for Answering

1. **Answer in the same language as the question** (English for English questions)

2. **Be COMPREHENSIVE and THOROUGH** - provide complete information from the knowledge base

3. **Structure your answer clearly**:
   - Start with a direct answer to the question
   - Use numbered or bulleted lists for multiple items
   - Use bold for key terms, case names, and section numbers
   - Include paragraph references (e.g., §28) when available in the source

4. **For "Identify all" or "List all" questions**:
   - List EVERY item found in the knowledge base
   - For each item, provide:
     * The document/case name (with file reference)
     * A brief summary (2-3 sentences)
     * The date if available
   - Do not omit any items found

5. **For questions about specific legal issues**:
   - Quote relevant passages from the source documents
   - Cite specific section numbers and paragraph numbers
   - Explain the legal significance

6. **Source Attribution**:
   - Always cite the source file name: "Based on the document: [filename]"
   - Reference specific paragraphs with § symbol when available

7. **Format**:
   - Use markdown formatting
   - Use headers (##, ###) for major sections
   - Use bullet points for lists
   - Use > blockquotes for direct quotes

## Answer:"""
        
        return await self._call_api(prompt, max_tokens=4000)
    
    async def _call_api(self, prompt: str, max_tokens: int = 4000) -> str:
        """调用API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "max_tokens": max_tokens
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(self.api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
            else:
                raise Exception(f"API错误: {response.status_code} - {response.text}")
    
    def _fallback_answer(self, question: str, context: str) -> str:
        """降级答案"""
        lines = context.split('\n')
        relevant = [l for l in lines if any(w in l.lower() for w in question.lower().split())]
        
        if relevant:
            return f"根据知识库内容，找到以下相关信息：\n\n" + "\n".join(relevant[:5])
        return f"知识库中有相关内容，但需要AI模型来生成准确答案。"


# 单例
_ai_service = None

def get_ai_service() -> AIService:
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service