# 🤖 SFC-Bot - AI 知识库问答系统（增强版）

一个基于 React + Python FastAPI 的 Web 应用，支持**多文件/文件夹批量上传**、**自动建立知识库**和**基于知识库的精准问答**。

## ✨ 功能特性

### 📁 文件上传
- **单个文件上传** - 拖拽或点击选择
- **文件夹上传** - 支持整个文件夹批量上传
- **ZIP 压缩包** - 自动解压并分析
- **多格式支持** - Excel、PDF、Word、文本、代码等

### 📊 智能分析
- **文本文档** - 内容统计、编码检测
- **代码文件** - 代码行数、注释统计、空行分析
- **Excel 文件** - 工作表提取、数据预览
- **PDF 文档** - 文本提取、页数统计
- **Word 文档** - 段落提取、内容分析

### 🧠 知识库功能（NEW！）
- **自动索引** - 上传文件时自动建立知识库索引
- **语义搜索** - 根据问题检索相关知识
- **精准问答** - 基于知识库内容生成准确答案
- **来源引用** - 显示答案的参考文件来源
- **术语一致性** - 自动处理同义词（如 court/Tribunal）

### 💬 AI 对话
- 基于知识库的智能问答
- 内容分析
- 上下文理解

## 🏗️ 项目结构

```
SFC-Bot/
├── backend/              # Python 后端
│   ├── main.py          # FastAPI 主入口（增强版）
│   ├── config.py        # 配置文件
│   ├── requirements.txt # Python 依赖
│   ├── services/        # 业务服务
│   │   ├── file_analyzer.py  # 文件分析（支持 Office/PDF）
│   │   ├── ai_service.py     # AI 服务
│   │   └── knowledge_base.py # 知识库索引与检索（NEW）
│   ├── utils/           # 工具函数
│   │   └── logger.py    # 日志工具
│   ├── uploads/         # 上传文件存储
│   ├── knowledge_index/ # 知识库索引存储（自动生成）
│   └── logs/            # 日志文件
├── frontend/            # React 前端
│   ├── src/
│   │   ├── App.jsx      # 主应用组件
│   │   ├── components/  # React 组件
│   │   │   ├── FileUpload.jsx    # 文件上传（支持文件夹）
│   │   │   ├── ChatBox.jsx       # 聊天对话框
│   │   │   └── AnalysisResult.jsx # 分析结果展示
│   │   ├── api/         # API 客户端
│   │   └── styles/      # 样式文件
│   ├── package.json
│   └── vite.config.js
├── README.md            # 本文件
└── docker-compose.yml   # Docker 部署
```

## 🚀 快速开始

### 前置要求

- Python 3.9+
- Node.js 18+
- npm 或 yarn

### 1. 安装后端依赖

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖（包含 Office/PDF 支持）
pip install -r requirements.txt
```

### 2. 启动后端服务

```bash
# 在 backend 目录下，虚拟环境已激活
python main.py

# 或
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

后端服务：http://localhost:8001
API 文档：http://localhost:8001/api/v1/docs

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动前端

```bash
npm run dev
```

前端服务：http://localhost:5173

### 5. 访问应用

打开浏览器：http://localhost:5173

## 📖 支持的文件格式

### 文本文档
| 格式 | 扩展名 | 说明 |
|------|--------|------|
| 纯文本 | .txt | 基础文本文件 |
| Markdown | .md | 标记文档 |

### 代码文件
| 格式 | 扩展名 |
|------|--------|
| Python | .py |
| JavaScript | .js, .jsx |
| TypeScript | .ts, .tsx |
| Java | .java |
| C/C++ | .c, .cpp, .h |
| Web | .html, .css |
| 数据 | .json, .yaml, .yml, .xml, .csv |

### Office 文档
| 格式 | 扩展名 | 功能 |
|------|--------|------|
| Excel | .xlsx, .xls | 工作表提取、数据预览 |
| Word | .docx | 段落提取、内容分析 |
| PDF | .pdf | 文本提取、页数统计 |

## 📝 API 接口

### 上传单个文件
```
POST /api/v1/upload
Content-Type: multipart/form-data

参数：file (文件)
```

### 上传文件夹
```
POST /api/v1/upload-folder
Content-Type: multipart/form-data

参数：
- files (多个文件)
- folder_name (文件夹名称)
```

### 上传 ZIP 压缩包
```
POST /api/v1/upload-zip
Content-Type: multipart/form-data

参数：file (ZIP 文件)
```

### 分析内容
```
POST /api/v1/analyze
Content-Type: application/json

{
  "content": "要分析的文本",
  "question": "可选的问题"
}
```

### 聊天对话
```
POST /api/v1/chat
Content-Type: application/json

{
  "message": "用户消息",
  "context": []
}
```

### 知识库问答（NEW！）
```
POST /api/v1/knowledge-base/query
Content-Type: application/json

{
  "question": "你的问题"
}

响应示例：
{
  "success": true,
  "data": {
    "answer": "基于知识库的答案",
    "sources": [
      {
        "filename": "document.pdf",
        "relevance_score": 5
      }
    ],
    "from_knowledge_base": true
  }
}
```

### 搜索知识库
```
GET /api/v1/knowledge-base/search?q=关键词&top_k=5
```

### 获取知识库统计
```
GET /api/v1/knowledge-base/stats
```

### 重新索引知识库
```
POST /api/v1/knowledge-base/reindex
```

### 获取文件列表
```
GET /api/v1/files
```

### 删除文件/文件夹
```
DELETE /api/v1/files/{filename}
```

## 🔧 配置

### 环境变量

创建 `.env` 文件：

```bash
# AI API 密钥（可选）
AI_API_KEY=your_api_key_here

# 服务配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8001
LOG_LEVEL=INFO
```

### 文件限制

- 最大文件大小：10MB
- 批量上传：建议不超过 50 个文件
- 文件夹上传：自动包含子目录

## 🧪 测试

### 后端测试
```bash
cd backend
source venv/bin/activate
pytest
```

## 🐳 Docker 部署

```bash
docker-compose up -d
```

## 📊 功能对比

| 功能 | 基础版 | 增强版 |
|------|--------|--------|
| 文本文件 | ✅ | ✅ |
| 代码文件 | ✅ | ✅ |
| Excel | ❌ | ✅ |
| PDF | ❌ | ✅ |
| Word | ❌ | ✅ |
| 文件夹上传 | ❌ | ✅ |
| ZIP 解压 | ❌ | ✅ |
| **知识库索引** | ❌ | ✅ |
| **语义搜索** | ❌ | ✅ |
| **精准问答** | ❌ | ✅ |
| **来源引用** | ❌ | ✅ |

## 🔍 知识库使用说明

### 工作流程

1. **上传文件** → 自动提取内容并建立索引
2. **提出问题** → 系统搜索相关知识
3. **生成答案** → 基于检索到的内容生成精准回答
4. **显示来源** → 标注答案参考了哪些文件

### 术语一致性

系统会自动处理法律术语的同义问题，例如：
- "court" 和 "Tribunal" 在法律语境中视为同一概念
- 搜索时会自动匹配相关术语

### 最佳实践

- 上传相关文件后再提问
- 问题要具体明确
- 支持批量上传整个文件夹
- 可随时查看知识库统计信息

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**版本**: 1.3.0（知识库增强版）
**更新时间**: 2026 年 3 月
**新增功能**: 知识库索引、语义搜索、精准问答、来源引用
