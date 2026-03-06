# RAG Bot 使用示例

本文档展示了 RAG Bot 的常见使用场景和 API 调用示例。

---

## 场景 1: 单个文件问答

### 步骤

1. **上传文件**
```bash
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@legal_document.pdf"
```

2. **提问**
```bash
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "这份合同的付款条款是什么？"}'
```

3. **响应示例**
```json
{
  "success": true,
  "data": {
    "answer": "根据合同第 3.2 条，付款方式为：\n1. 首付款：合同签订后 7 个工作日内支付 30%\n2. 进度款：项目完成 50% 后支付 40%\n3. 尾款：项目验收合格后 30 天内支付剩余 30%",
    "sources": [
      {"filename": "legal_document.pdf", "relevance_score": 8}
    ],
    "from_knowledge_base": true
  }
}
```

---

## 场景 2: 批量上传文件夹

### 准备文件结构
```
my_docs/
├── contract_2024.pdf
├── terms_and_conditions.docx
├── pricing.xlsx
└── faq.txt
```

### 上传文件夹
```bash
curl -X POST http://localhost:8001/api/v1/upload-folder \
  -F "files=@my_docs/contract_2024.pdf" \
  -F "files=@my_docs/terms_and_conditions.docx" \
  -F "files=@my_docs/pricing.xlsx" \
  -F "files=@my_docs/faq.txt" \
  -F "folder_name=project_docs"
```

### 跨文档提问
```bash
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "总结一下所有文档的关键内容"}'
```

---

## 场景 3: 法律文档检索

### 上传法律文件
```bash
# 上传多个法律文档
for file in legal_cases/*.pdf; do
  curl -X POST http://localhost:8001/api/v1/upload \
    -F "file=@$file"
done
```

### 检索特定案例
```bash
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "SFAT 关于 interlocutory applications 的裁决有哪些？"}'
```

### 搜索关键词
```bash
curl "http://localhost:8001/api/v1/knowledge-base/search?q=interlocutory&top_k=10"
```

---

## 场景 4: 技术支持知识库

### 上传产品文档
```bash
# 上传产品手册
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@product_manual.pdf"

# 上传 FAQ
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@faq.txt"

# 上传 API 文档
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@api_reference.md"
```

### 常见问题问答
```bash
# 安装问题
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "如何安装这个产品？"}'

# 故障排查
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "错误代码 500 是什么意思？如何解决？"}'

# API 使用
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "认证 API 如何使用？"}'
```

---

## 场景 5: 学术研究助手

### 上传论文和文献
```bash
# 批量上传 PDF 论文
for paper in papers/*.pdf; do
  curl -X POST http://localhost:8001/api/v1/upload \
    -F "file=@$paper"
done
```

### 文献检索
```bash
# 查找特定主题的论文
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "关于机器学习在医疗诊断中的应用有哪些研究？"}'

# 查找特定方法
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "哪些论文使用了深度学习方法？"}'
```

### 获取知识库统计
```bash
curl http://localhost:8001/api/v1/knowledge-base/stats
```

---

## 场景 6: 企业内部知识库

### 上传公司文档
```bash
# 员工手册
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@employee_handbook.pdf"

# 财务制度
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@finance_policy.docx"

# IT 规范
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@it_guidelines.md"
```

### 员工常见问题
```bash
# 休假政策
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "年假有多少天？如何申请？"}'

# 报销流程
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "差旅费报销流程是什么？"}'

# IT 支持
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "如何申请新的软件许可证？"}'
```

---

## 场景 7: 知识库管理

### 查看统计信息
```bash
curl http://localhost:8001/api/v1/knowledge-base/stats
```

响应示例：
```json
{
  "success": true,
  "data": {
    "total_files": 15,
    "total_chunks": 342,
    "files": [
      {"file_id": "doc1.pdf_123456", "filename": "doc1.pdf", "chunk_count": 23},
      {"file_id": "doc2.docx_789012", "filename": "doc2.docx", "chunk_count": 18}
    ]
  }
}
```

### 重新索引
```bash
# 系统重启后重建索引
curl -X POST http://localhost:8001/api/v1/knowledge-base/reindex
```

### 清空知识库
```bash
curl -X DELETE http://localhost:8001/api/v1/knowledge-base/clear
```

### 搜索测试
```bash
# 测试搜索功能
curl "http://localhost:8001/api/v1/knowledge-base/search?q=关键词&top_k=5"
```

---

## 场景 8: 前端集成示例

### React 组件调用

```jsx
import { queryKnowledgeBase } from './api/client'

async function handleQuestion(question) {
  try {
    const result = await queryKnowledgeBase(question)
    
    if (result.success) {
      const { answer, sources } = result.data
      
      // 显示答案
      console.log('答案:', answer)
      
      // 显示来源
      if (sources && sources.length > 0) {
        console.log('来源:')
        sources.forEach(source => {
          console.log(`- ${source.filename} (相关度：${source.relevance_score})`)
        })
      }
    }
  } catch (error) {
    console.error('查询失败:', error)
  }
}
```

### 流式响应（高级）

```javascript
async function streamQuery(question) {
  const response = await fetch('/api/v1/knowledge-base/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, stream: true })
  })
  
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    
    const chunk = decoder.decode(value)
    console.log('收到数据块:', chunk)
    // 实时更新 UI
  }
}
```

---

## 性能测试

### 批量查询测试

```bash
#!/bin/bash
# 测试并发查询性能

for i in {1..10}; do
  curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
    -H "Content-Type: application/json" \
    -d "{\"question\": \"测试问题 $i\"}" &
done

wait
echo "完成 10 个并发查询"
```

### 响应时间测试

```bash
# 使用 httpie 测试响应时间
http --timing POST http://localhost:8001/api/v1/knowledge-base/query \
  question="测试问题"
```

---

## 故障排查

### 检查服务状态
```bash
curl http://localhost:8001/health
```

### 查看后端日志
```bash
tail -f backend/logs/sfc_bot_*.log
```

### 测试文件上传
```bash
# 上传测试文件
echo "测试内容" > test.txt
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@test.txt"
```

### 验证知识库
```bash
# 检查索引文件
ls -la backend/knowledge_index/

# 查看索引内容
cat backend/knowledge_index/index.json | jq
```

---

**最后更新**: 2026 年 3 月 5 日
