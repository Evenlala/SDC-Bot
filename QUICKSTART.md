# 🚀 SFC-Bot 快速开始指南

## 5 分钟上手

### 步骤 1: 安装依赖

**后端**（macOS/Linux）：
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**后端**（Windows）：
```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**前端**：
```bash
cd frontend
npm install
```

### 步骤 2: 配置 API 密钥

在 `backend/.env` 文件中配置：

```bash
# 通义千问 API 密钥（用于 AI 问答）
DASHSCOPE_API_KEY=your_api_key_here

# 服务配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8001
LOG_LEVEL=INFO
```

获取 API 密钥：https://dashscope.console.aliyun.com/

### 步骤 3: 启动服务

**方式 1: 使用启动脚本（推荐）**

macOS/Linux:
```bash
./start.sh
```

Windows:
```cmd
start.bat
```

**方式 2: 手动启动**

终端 1 - 后端：
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py
```

终端 2 - 前端：
```bash
cd frontend
npm run dev
```

### 步骤 4: 访问应用

打开浏览器：**http://localhost:5173**

你会看到：
- 左侧：文件上传区域
- 右侧：智能对话窗口

## 使用知识库功能

### 场景 1: 单个文件问答

1. **上传文件**
   - 拖拽 `sample_legal_terms.txt` 到上传区域
   - 或点击"选择文件"按钮

2. **查看分析结果**
   - 文件内容统计
   - 自动提取的关键信息

3. **提问**
   ```
   court 和 Tribunal 有什么区别？
   ```

4. **查看答案**
   - AI 基于文件内容生成答案
   - 显示参考来源

### 场景 2: 文件夹批量上传

1. **准备文件夹**
   ```
   my_docs/
   ├── contract.pdf
   ├── terms.docx
   └── notes.txt
   ```

2. **上传文件夹**
   - 点击"选择文件夹"按钮
   - 选择 `my_docs` 文件夹

3. **系统处理**
   - 自动上传所有文件
   - 建立知识库索引
   - 显示：`已添加 X 个文本块到知识库`

4. **跨文档提问**
   ```
   合同的付款条款是什么？
   总结一下所有文档的关键内容
   ```

### 场景 3: ZIP 压缩包上传

1. **压缩文件**
   ```bash
   zip -r docs.zip my_docs/
   ```

2. **上传 ZIP**
   - 拖拽 `docs.zip` 到上传区域
   - 系统自动解压

3. **开始问答**

## 常用问题示例

### 法律文档
```
- court 是什么意思？
- Tribunal 和 court 有什么区别？
- 司法程序包括哪些步骤？
- 这份合同的违约责任是什么？
```

### 技术文档
```
- 这个 API 如何使用？
- 安装步骤是什么？
- 有哪些配置选项？
- 常见问题如何解决？
```

### 商业文档
```
- 付款条款是什么？
- 交付时间是多久？
- 保修期多长？
- 联系方式有哪些？
```

## API 使用

### 测试 API

```bash
# 1. 上传文件
curl -X POST http://localhost:8001/api/v1/upload \
  -F "file=@sample_legal_terms.txt"

# 2. 知识库问答
curl -X POST http://localhost:8001/api/v1/knowledge-base/query \
  -H "Content-Type: application/json" \
  -d '{"question": "court 是什么意思？"}'

# 3. 查看知识库统计
curl http://localhost:8001/api/v1/knowledge-base/stats
```

### API 文档

访问：**http://localhost:8001/api/v1/docs**

Swagger UI 界面，可以在线测试所有 API。

## 故障排除

### 问题 1: 后端启动失败

**错误**: `ModuleNotFoundError`

**解决**:
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### 问题 2: 前端无法连接后端

**错误**: `Network Error`

**检查**:
1. 后端是否启动（http://localhost:8001/health）
2. CORS 配置是否正确
3. 防火墙设置

### 问题 3: AI 回答不可用

**错误**: "AI 功能还在配置中"

**解决**:
1. 检查 `backend/.env` 文件
2. 确认 `DASHSCOPE_API_KEY` 已配置
3. 重启后端服务

### 问题 4: 知识库搜索结果为空

**原因**: 文件未成功索引

**解决**:
1. 检查文件是否上传成功
2. 查看后端日志
3. 尝试重新索引：
   ```bash
   curl -X POST http://localhost:8001/api/v1/knowledge-base/reindex
   ```

## 支持的文件格式

### 文本文档
✅ `.txt`, `.md`

### Office 文档
✅ `.xlsx`, `.xls` (Excel)
✅ `.docx` (Word)
✅ `.pdf` (PDF)

### 代码文件
✅ `.py`, `.js`, `.ts`, `.jsx`, `.tsx`
✅ `.java`, `.cpp`, `.c`, `.h`
✅ `.html`, `.css`

### 数据文件
✅ `.json`, `.yaml`, `.yml`, `.xml`, `.csv`

## 性能建议

### 文件大小
- 单个文件：< 10MB
- 批量上传：< 50 个文件
- 文件夹：< 100MB

### 最佳实践
1. 上传相关文件后再提问
2. 问题要具体明确
3. 定期清理不需要的文件
4. 大文件建议分割成小文件

## 下一步

### 学习更多
- 📖 阅读 [KNOWLEDGE_BASE.md](./KNOWLEDGE_BASE.md) - 详细使用指南
- 🎯 查看 [DEMO.md](./DEMO.md) - 完整演示
- 📋 参考 [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) - 技术细节

### 高级功能
- API 集成
- 自定义索引策略
- 批量处理脚本
- 知识库管理

### 获取帮助
- 查看项目文档
- 提交 Issue
- 联系开发者

---

**版本**: 1.3.0
**更新时间**: 2026 年 3 月 4 日
**状态**: ✅ 生产就绪

祝你使用愉快！🎉
