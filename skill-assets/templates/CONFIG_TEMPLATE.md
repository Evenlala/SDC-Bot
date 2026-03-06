# RAG Bot 配置模板

## 环境变量配置

复制此文件为 `backend/.env` 并填入实际值：

```bash
# ==================== AI 配置 ====================

# 通义千问 API 密钥（必需）
# 获取地址：https://dashscope.console.aliyun.com/apiKey
DASHSCOPE_API_KEY=sk-your-api-key-here

# AI 模型选择
# 可选：qwen-max, qwen-plus, qwen-turbo, MiniMax-M2.5
AI_MODEL=qwen-max

# ==================== 服务配置 ====================

# 后端服务
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8001

# 日志级别
# 可选：DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO

# ==================== 文件限制 ====================

# 最大文件大小（字节）
# 默认：10MB
MAX_FILE_SIZE=10485760

# 批量上传最大文件数
MAX_BATCH_SIZE=50

# ==================== 知识库配置 ====================

# 文本分块大小（字符数）
CHUNK_SIZE=500

# 分块重叠（字符数）
CHUNK_OVERLAP=50

# 检索返回数量
SEARCH_TOP_K=5

# 上下文最大长度（字符数）
CONTEXT_MAX_TOKENS=3000

# ==================== 向量搜索（可选） ====================

# 是否启用向量搜索
# 可选：true, false
VECTOR_SEARCH_ENABLED=false

# 向量模型
# 可选：paraphrase-multilingual-MiniLM-L12-v2, etc.
VECTOR_MODEL=paraphrase-multilingual-MiniLM-L12-v2

# ==================== CORS 配置 ====================

# 允许的前端地址（多个用逗号分隔）
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## 配置说明

### AI 配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `DASHSCOPE_API_KEY` | 通义千问 API 密钥 | 必需 |
| `AI_MODEL` | AI 模型选择 | qwen-max |

**模型选择建议：**
- `qwen-max`: 最强能力，适合复杂问答
- `qwen-plus`: 平衡性能和成本
- `qwen-turbo`: 快速响应，适合简单任务
- `MiniMax-M2.5`: 备选模型

### 知识库配置

| 参数 | 说明 | 推荐值 |
|------|------|--------|
| `CHUNK_SIZE` | 文本分块大小 | 500 |
| `CHUNK_OVERLAP` | 分块重叠 | 50 |
| `SEARCH_TOP_K` | 检索返回数量 | 5 |
| `CONTEXT_MAX_TOKENS` | 上下文最大长度 | 3000 |

**调优建议：**
- 长文档：增加 `CHUNK_SIZE` 到 800-1000
- 高精度：增加 `SEARCH_TOP_K` 到 10
- 复杂问题：增加 `CONTEXT_MAX_TOKENS` 到 4000

### 向量搜索配置

启用向量搜索需要额外安装依赖：

```bash
cd backend
source venv/bin/activate
pip install sentence-transformers faiss-cpu
```

然后在 `.env` 中设置：
```bash
VECTOR_SEARCH_ENABLED=true
```

## 安全建议

1. **不要提交 `.env` 文件到版本控制**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **使用环境变量管理敏感信息**
   ```bash
   # 生产环境建议使用环境变量
   export DASHSCOPE_API_KEY=your-key
   ```

3. **定期轮换 API 密钥**
   - 每 3-6 个月更新一次
   - 旧密钥失效前确保新密钥已部署

## 性能调优

### 开发环境
```bash
LOG_LEVEL=DEBUG
BACKEND_HOST=127.0.0.1
```

### 生产环境
```bash
LOG_LEVEL=WARNING
BACKEND_HOST=0.0.0.0
MAX_FILE_SIZE=5242880  # 5MB
```

### 高并发场景
```bash
# 需要配合 uvicorn workers 使用
# uvicorn main:app --workers 4
SEARCH_TOP_K=3  # 减少检索数量
CONTEXT_MAX_TOKENS=2000  # 减少上下文
```

---

**最后更新**: 2026 年 3 月 5 日
