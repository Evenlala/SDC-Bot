# RAG Bot 构建技能

## 技能描述

本技能沉淀了使用 OpenClaw 构建 RAG（Retrieval-Augmented Generation）知识库问答机器人的完整实现过程。适用于需要从零搭建支持文件上传、智能索引、语义检索和 AI 问答的知识库系统的场景。

**核心能力：**
- 📁 多格式文件上传与解析（PDF/Word/Excel/文本/代码）
- 🧠 自动知识库索引（文本分块、持久化存储）
- 🔍 关键词检索 + 向量语义搜索（可选）
- 💬 基于检索上下文的 AI 精准问答
- 📊 答案来源引用与可信度标注

---

## 适用场景

1. **企业内部知识库** - 员工文档、制度手册、培训材料问答
2. **法律/合规文档** - 合同、法规、案例检索与解读
3. **技术支持系统** - 产品手册、FAQ、故障排查指南
4. **学术研究助手** - 论文、报告、文献资料检索
5. **个人知识管理** - 笔记、书签、文档的智能检索

---

## 技术栈

### 后端
- **框架**: Python FastAPI
- **AI 模型**: 通义千问 (DashScope) / MiniMax
- **文件处理**: openpyxl, pypdf, python-docx, chardet
- **向量搜索**: sentence-transformers (可选)
- **日志**: loguru

### 前端
- **框架**: React 18 + Vite
- **UI**: 原生组件 + 自定义样式
- **状态管理**: React Hooks
- **API 通信**: Axios/fetch

### 数据存储
- **索引**: JSON 文件（轻量级，无需数据库）
- **文件**: 本地文件系统
- **向量索引**: FAISS / Chroma (可选)

---

## 项目结构

```
RAG-Bot/
├── backend/
│   ├── main.py                 # FastAPI 主入口
│   ├── config.py               # 配置管理
│   ├── requirements.txt        # Python 依赖
│   ├── services/
│   │   ├── ai_service.py       # AI 服务（问答/分析）
│   │   ├── knowledge_base.py   # 知识库核心（索引/检索）
│   │   ├── knowledge_base_v3.py # 向量增强版知识库
│   │   ├── file_analyzer.py    # 文件解析服务
│   │   └── embedding_service.py # 向量嵌入服务
│   ├── utils/
│   │   └── logger.py           # 日志工具
│   ├── uploads/                # 上传文件存储
│   ├── knowledge_index/        # 知识库索引（自动生成）
│   └── logs/                   # 日志文件
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # 主应用
│   │   ├── components/
│   │   │   ├── FileUpload.jsx  # 文件上传组件
│   │   │   ├── ChatBox.jsx     # 聊天对话框
│   │   │   └── AnalysisResult.jsx # 分析结果
│   │   ├── api/
│   │   │   └── client.js       # API 客户端
│   │   └── styles/             # 样式文件
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml          # Docker 部署
├── README.md                   # 项目说明
├── QUICKSTART.md               # 快速开始
└── AI_CONFIG.md                # AI 配置指南
```

---

## 实现步骤

### 步骤 1: 初始化项目

```bash
# 创建项目目录
mkdir -p RAG-Bot/{backend,frontend}
cd RAG-Bot

# 初始化后端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 创建 requirements.txt
cat > requirements.txt << EOF
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
httpx==0.25.2
loguru==0.7.2
python-dotenv==1.0.0
pydantic==2.5.0
openpyxl==3.1.2
xlrd==2.0.1
pypdf==3.17.0
python-docx==1.1.0
chardet==5.2.0
sentence-transformers==2.2.2  # 可选：向量搜索
faiss-cpu==1.7.4               # 可选：向量索引
EOF

pip install -r requirements.txt
```

### 步骤 2: 创建后端配置

**backend/config.py:**
```python
from pathlib import Path

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
LOG_DIR = BASE_DIR / "logs"
KNOWLEDGE_INDEX_DIR = BASE_DIR / "knowledge_index"

# 创建目录
UPLOAD_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
KNOWLEDGE_INDEX_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {
    '.txt', '.md', '.py', '.js', '.ts', '.jsx', '.tsx',
    '.java', '.cpp', '.c', '.h', '.html', '.css',
    '.json', '.yaml', '.yml', '.xml', '.csv',
    '.xlsx', '.xls', '.docx', '.pdf'
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
API_PREFIX = "/api/v1"
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000"]
```

### 步骤 3: 实现文件解析服务

**backend/services/file_analyzer.py:**
```python
from pathlib import Path
from typing import Dict, Any
import chardet

class FileAnalyzer:
    """文件内容解析器"""
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """分析文件并提取内容"""
        path = Path(file_path)
        ext = path.suffix.lower()
        
        result = {
            "filename": path.name,
            "size_bytes": path.stat().st_size,
            "type": self._get_file_type(ext),
        }
        
        # 提取内容
        try:
            if ext in ['.txt', '.md', '.py', '.js', '.ts', '.json', '.yaml', '.yml', '.xml', '.csv']:
                result["content"] = self._read_text_file(file_path)
            elif ext in ['.xlsx', '.xls']:
                result["content"] = self._read_excel(file_path)
            elif ext == '.pdf':
                result["content"] = self._read_pdf(file_path)
            elif ext == '.docx':
                result["content"] = self._read_word(file_path)
            else:
                result["content"] = self._read_text_file(file_path)
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def _get_file_type(self, ext: str) -> str:
        """获取文件类型"""
        text_exts = ['.txt', '.md', '.py', '.js', '.ts', '.jsx', '.tsx']
        code_exts = ['.java', '.cpp', '.c', '.h', '.html', '.css']
        data_exts = ['.json', '.yaml', '.yml', '.xml', '.csv']
        office_exts = ['.xlsx', '.xls', '.docx', '.pdf']
        
        if ext in text_exts:
            return "text"
        elif ext in code_exts:
            return "code"
        elif ext in data_exts:
            return "data"
        elif ext in office_exts:
            return "office"
        return "unknown"
    
    def _read_text_file(self, file_path: str) -> str:
        """读取文本文件"""
        with open(file_path, 'rb') as f:
            raw = f.read()
        encoding = chardet.detect(raw)['encoding'] or 'utf-8'
        return raw.decode(encoding, errors='ignore')
    
    def _read_excel(self, file_path: str) -> str:
        """读取 Excel 文件"""
        from openpyxl import load_workbook
        wb = load_workbook(file_path, data_only=True)
        content = []
        for sheet in wb.sheetnames:
            ws = wb[sheet]
            content.append(f"=== {sheet} ===")
            for row in ws.iter_rows(values_only=True):
                content.append("\t".join(str(cell) for cell in row if cell is not None))
        return "\n".join(content)
    
    def _read_pdf(self, file_path: str) -> str:
        """读取 PDF 文件"""
        from pypdf import PdfReader
        reader = PdfReader(file_path)
        content = []
        for page in reader.pages:
            content.append(page.extract_text())
        return "\n\n".join(content)
    
    def _read_word(self, file_path: str) -> str:
        """读取 Word 文件"""
        from docx import Document
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    
    def analyze_directory(self, dir_path: str) -> Dict[str, Any]:
        """分析目录"""
        from pathlib import Path
        path = Path(dir_path)
        files = list(path.rglob('*'))
        
        return {
            "total_files": len([f for f in files if f.is_file()]),
            "total_dirs": len([f for f in files if f.is_dir()]),
            "total_size": sum(f.stat().st_size for f in files if f.is_file()),
        }
```

### 步骤 4: 实现知识库核心服务

**backend/services/knowledge_base.py:**
```python
import os
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime

class KnowledgeBase:
    """知识库核心实现"""
    
    def __init__(self, index_dir: str = None):
        self.index_dir = Path(index_dir) if index_dir else Path(__file__).parent.parent / "knowledge_index"
        self.index_dir.mkdir(exist_ok=True)
        
        self.index_file = self.index_dir / "index.json"
        self.chunks_file = self.index_dir / "chunks.json"
        
        self.index = self._load_index()
        self.chunks = self._load_chunks()
    
    def _load_index(self) -> Dict:
        if self.index_file.exists():
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _load_chunks(self) -> Dict:
        if self.chunks_file.exists():
            with open(self.chunks_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_index(self):
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)
    
    def _save_chunks(self):
        with open(self.chunks_file, 'w', encoding='utf-8') as f:
            json.dump(self.chunks, f, ensure_ascii=False, indent=2)
    
    def _split_into_chunks(self, content: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """文本分块"""
        chunks = []
        start = 0
        content_length = len(content)
        
        while start < content_length:
            end = start + chunk_size
            if end < content_length:
                # 在句子边界切断
                newline_pos = content.rfind('\n', start, end)
                if newline_pos > start + chunk_size // 2:
                    end = newline_pos + 1
                else:
                    period_pos = content.rfind('.', start, end)
                    if period_pos > start + chunk_size // 2:
                        end = period_pos + 1
            
            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap if end < content_length else content_length
        
        return chunks if chunks else [content]
    
    def add_file(self, file_id: str, filename: str, content: str, metadata: Dict = None) -> Dict:
        """添加文件到知识库"""
        content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
        
        # 检查重复
        if file_id in self.index:
            old_chunks = self.index[file_id].get('chunks', [])
            for chunk_id in old_chunks:
                self.chunks.pop(chunk_id, None)
        
        # 分块
        chunks = self._split_into_chunks(content)
        chunk_ids = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{file_id}_chunk_{i}"
            chunk_ids.append(chunk_id)
            self.chunks[chunk_id] = {
                "file_id": file_id,
                "filename": filename,
                "content": chunk,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "created_at": datetime.now().isoformat(),
            }
        
        # 更新索引
        self.index[file_id] = {
            "filename": filename,
            "content_hash": content_hash,
            "chunk_count": len(chunks),
            "chunks": chunk_ids,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        
        self._save_index()
        self._save_chunks()
        
        return {"success": True, "file_id": file_id, "chunk_count": len(chunks)}
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """关键词搜索"""
        query_terms = [t for t in query.lower().split() if len(t) > 1]
        scored_chunks = []
        
        for chunk_id, chunk_data in self.chunks.items():
            content = chunk_data["content"].lower()
            score = 0
            
            for term in query_terms:
                if term in content:
                    score += 1
            
            if query.lower() in content:
                score += 5
            
            if score > 0:
                scored_chunks.append({
                    "chunk_id": chunk_id,
                    "filename": chunk_data["filename"],
                    "content": chunk_data["content"],
                    "score": score,
                })
        
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        return scored_chunks[:top_k]
    
    def get_context(self, query: str, max_tokens: int = 3000) -> Tuple[str, List[Dict]]:
        """获取相关上下文"""
        results = self.search(query, top_k=10)
        
        if not results:
            return "", []
        
        context_parts = []
        sources = []
        current_length = 0
        
        for result in results:
            if current_length + len(result["content"]) > max_tokens:
                break
            
            context_parts.append(f"[来源：{result['filename']}]\n{result['content']}")
            sources.append({
                "filename": result['filename'],
                "relevance_score": result['score'],
            })
            current_length += len(result["content"])
        
        return "\n\n---\n\n".join(context_parts), sources
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "total_files": len(self.index),
            "total_chunks": len(self.chunks),
        }
    
    def clear(self):
        """清空知识库"""
        self.index = {}
        self.chunks = {}
        self._save_index()
        self._save_chunks()


# 单例
_kb_instance = None

def get_knowledge_base() -> KnowledgeBase:
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
    return _kb_instance
```

### 步骤 5: 实现 AI 服务

**backend/services/ai_service.py:**
```python
import os
import json
import httpx
from typing import Dict, Any, List
from loguru import logger

from .knowledge_base import get_knowledge_base

class AIService:
    """AI 问答服务"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.model = "qwen-max"
        self.initialized = self.api_key is not None
        self.knowledge_base = get_knowledge_base()
    
    async def answer_from_knowledge_base(self, question: str) -> Dict:
        """基于知识库回答问题"""
        context, sources = self.knowledge_base.get_context(question, max_tokens=3000)
        
        if not context:
            return {
                "success": True,
                "answer": "抱歉，知识库中没有相关内容。",
                "sources": [],
                "from_knowledge_base": True,
            }
        
        if self.initialized:
            answer = await self._generate_answer(question, context)
        else:
            answer = f"[基础模式] 找到相关内容，但未配置 AI API。\n\n{context[:500]}..."
        
        return {
            "success": True,
            "answer": answer,
            "sources": sources,
            "from_knowledge_base": True,
        }
    
    async def _generate_answer(self, question: str, context: str) -> str:
        """调用 AI API 生成答案"""
        prompt = f"""请根据以下知识库内容回答问题。

## 知识库内容
{context}

## 用户问题
{question}

## 要求
1. 用中文回答
2. 答案要准确、简洁
3. 如果知识库中没有相关信息，请如实告知
"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "input": {"messages": [{"role": "user", "content": prompt}]},
            "parameters": {"temperature": 0.7, "max_tokens": 1500}
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data["output"]["choices"][0]["message"]["content"]
            else:
                raise Exception(f"AI API 错误：{response.status_code}")
```

### 步骤 6: 创建 FastAPI 主入口

**backend/main.py:**
```python
import os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from config import UPLOAD_DIR, API_PREFIX, CORS_ORIGINS, ALLOWED_EXTENSIONS
from services.file_analyzer import FileAnalyzer
from services.ai_service import AIService
from services.knowledge_base import get_knowledge_base

app = FastAPI(title="RAG-Bot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

file_analyzer = FileAnalyzer()
ai_service = AIService(api_key=os.getenv("DASHSCOPE_API_KEY"))
knowledge_base = get_knowledge_base()

class KnowledgeBaseQuery(BaseModel):
    question: str

@app.get("/")
async def root():
    return {"service": "RAG-Bot API", "status": "running"}

@app.post(f"{API_PREFIX}/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文件并自动索引"""
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"不支持的文件类型：{ext}")
    
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        import shutil
        shutil.copyfileobj(file.file, buffer)
    
    analysis = file_analyzer.analyze_file(str(file_path))
    
    # 添加到知识库
    kb_result = None
    if "content" in analysis and analysis.get("content"):
        file_id = f"{file.filename}_{file_path.stat().st_mtime}"
        kb_result = knowledge_base.add_file(
            file_id=file_id,
            filename=file.filename,
            content=analysis["content"],
        )
    
    return {
        "success": True,
        "filename": file.filename,
        "analysis": analysis,
        "knowledge_base": kb_result,
    }

@app.post(f"{API_PREFIX}/knowledge-base/query")
async def query_knowledge_base(request: KnowledgeBaseQuery):
    """知识库问答"""
    result = await ai_service.answer_from_knowledge_base(question=request.question)
    return {"success": True, "data": result}

@app.get(f"{API_PREFIX}/knowledge-base/stats")
async def get_stats():
    """获取知识库统计"""
    return {"success": True, "data": knowledge_base.get_stats()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

### 步骤 7: 创建前端应用

**frontend/src/App.jsx:**
```jsx
import { useState } from 'react'
import FileUpload from './components/FileUpload'
import ChatBox from './components/ChatBox'
import { uploadFile, queryKnowledgeBase } from './api/client'

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: '你好！我是知识库助手。上传文件后，我可以基于文件内容回答问题。' }
  ])
  const [isLoading, setIsLoading] = useState(false)

  const handleFileUpload = async (file) => {
    const result = await uploadFile(file)
    if (result.success) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `文件 "${result.filename}" 已上传并索引到知识库！`
      }])
    }
  }

  const handleSendMessage = async (message) => {
    setMessages(prev => [...prev, { role: 'user', content: message }])
    setIsLoading(true)

    try {
      const result = await queryKnowledgeBase(message)
      const answer = result.data.answer
      const sources = result.data.sources || []

      let responseText = answer
      if (sources.length > 0) {
        responseText += '\n\n📚 来源：' + sources.map(s => s.filename).join(', ')
      }

      setMessages(prev => [...prev, { role: 'assistant', content: responseText }])
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: '抱歉，处理问题时遇到错误。'
      }])
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div style={{ display: 'flex', height: '100vh' }}>
      <div style={{ width: '400px', borderRight: '1px solid #ddd', padding: '20px' }}>
        <h2>📁 文件上传</h2>
        <FileUpload onUpload={handleFileUpload} />
      </div>
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <ChatBox messages={messages} onSend={handleSendMessage} isLoading={isLoading} />
      </div>
    </div>
  )
}

export default App
```

**frontend/src/api/client.js:**
```javascript
const API_BASE = 'http://localhost:8001/api/v1'

export async function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  })
  
  return response.json()
}

export async function queryKnowledgeBase(question) {
  const response = await fetch(`${API_BASE}/knowledge-base/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  
  return response.json()
}

export async function getKnowledgeBaseStats() {
  const response = await fetch(`${API_BASE}/knowledge-base/stats`)
  return response.json()
}
```

### 步骤 8: 配置环境变量

**backend/.env:**
```bash
# AI API 密钥（通义千问）
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx

# 服务配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8001
LOG_LEVEL=INFO
```

### 步骤 9: 启动服务

```bash
# 终端 1 - 启动后端
cd backend
source venv/bin/activate
python main.py

# 终端 2 - 启动前端
cd frontend
npm install
npm run dev
```

访问：http://localhost:5173

---

## 核心 API 接口

| 端点 | 方法 | 功能 |
|------|------|------|
| `/api/v1/upload` | POST | 上传文件并自动索引 |
| `/api/v1/upload-folder` | POST | 批量上传文件夹 |
| `/api/v1/knowledge-base/query` | POST | 知识库问答 |
| `/api/v1/knowledge-base/search` | GET | 搜索知识库 |
| `/api/v1/knowledge-base/stats` | GET | 获取统计信息 |
| `/api/v1/knowledge-base/clear` | DELETE | 清空知识库 |
| `/api/v1/knowledge-base/reindex` | POST | 重新索引 |

---

## 关键技术点

### 1. 文本分块策略

```python
def _split_into_chunks(content, chunk_size=500, overlap=50):
    """
    - chunk_size: 每块 500 字符（平衡检索精度和上下文完整性）
    - overlap: 重叠 50 字符（避免切断语义）
    - 边界检测：优先在换行、句号处切断
    """
```

### 2. 检索评分算法

```python
# 关键词匹配
score = sum(1 for term in query_terms if term in content)

# 完整短语匹配加分
if query.lower() in content:
    score += 5

# 按得分排序返回 top_k
```

### 3. 上下文构建

```python
# 限制总长度（避免超出 AI token 限制）
max_tokens = 3000
context = "\n\n---\n\n".join(relevant_chunks)[:max_tokens]
```

### 4. 提示词工程

```python
prompt = f"""请根据以下知识库内容回答问题。

## 知识库内容
{context}

## 用户问题
{question}

## 要求
1. 用中文回答
2. 答案要准确、简洁
3. 如果知识库中没有相关信息，请如实告知
"""
```

---

## 性能优化建议

### 1. 向量搜索增强

```python
# 使用 sentence-transformers 生成向量
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
embeddings = model.encode(chunks)

# 使用 FAISS 进行相似度搜索
import faiss
index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(embeddings)
```

### 2. 混合检索

```python
# BM25 + 向量相似度加权
final_score = 0.6 * bm25_score + 0.4 * vector_similarity
```

### 3. 缓存热门查询

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_search(query):
    return knowledge_base.search(query)
```

### 4. 增量索引

```python
# 检测文件变化（基于哈希）
if content_hash in existing_hashes:
    logger.info("文件未变化，跳过索引")
else:
    add_to_index()
```

---

## 常见问题与解决方案

### Q1: 长文档超出 token 限制

**解决:**
- 增加分块大小（chunk_size=1000）
- 使用摘要模型预处理长文档
- 采用分层检索（先检索段落，再检索细节）

### Q2: 检索精度不高

**解决:**
- 引入向量搜索（语义相似度）
- 优化分词策略（中文使用 jieba）
- 添加同义词扩展（court = Tribunal）

### Q3: 答案不够准确

**解决:**
- 优化提示词（添加约束和示例）
- 增加检索结果数量（top_k=10）
- 使用更强大的 AI 模型（qwen-max）

### Q4: 响应速度慢

**解决:**
- 缓存热门查询结果
- 使用流式响应（SSE）
- 异步处理文件上传和索引

---

## 扩展方向

1. **多模态支持** - 图片 OCR、表格解析、图表理解
2. **对话历史** - 支持多轮对话和上下文记忆
3. **权限管理** - 基于用户的文档访问控制
4. **分析仪表板** - 查询统计、热门问题、知识库健康度
5. **API 网关** - 限流、认证、监控
6. **容器化部署** - Docker + Kubernetes

---

## 参考资源

- **DashScope 文档**: https://help.aliyun.com/zh/dashscope/
- **FastAPI 文档**: https://fastapi.tiangolo.com/
- **React 文档**: https://react.dev/
- **sentence-transformers**: https://www.sbert.net/

---

## 版本历史

- **v1.0.0** - 基础 RAG 功能实现
  - 文件上传与解析
  - 关键词检索
  - AI 问答集成

- **v1.1.0** - 向量搜索增强（可选）
  - sentence-transformers 集成
  - 混合检索（BM25 + 向量）

- **v1.2.0** - 性能优化
  - 增量索引
  - 查询缓存
  - 流式响应

---

**技能创建者**: AI Assistant  
**创建日期**: 2026 年 3 月 5 日  
**适用项目**: SFC-Bot 及类似 RAG 知识库系统
