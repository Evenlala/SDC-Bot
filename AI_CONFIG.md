# 🔑 AI 配置说明

## 如何启用 AI 智能分析

### 1. 获取 API 密钥

SFC-Bot 使用 **通义千问（灵积）** 提供 AI 分析能力。

**获取步骤：**

1. 访问：https://dashscope.console.aliyun.com/apiKey
2. 登录/注册阿里云账号
3. 点击"创建 API Key"
4. 复制生成的密钥

### 2. 配置密钥

编辑 `backend/.env` 文件：

```bash
# 将 your_api_key_here 替换为你的实际密钥
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 重启后端服务

```bash
cd backend
source venv/bin/activate

# 停止当前服务（Ctrl+C）
# 重新启动
python main.py
```

### 4. 验证配置

访问：http://localhost:8001

如果看到 `"ai_enabled": true`，说明配置成功！

---

## 💡 AI 功能说明

### 文件内容分析

上传文件后，AI 会：

1. **生成摘要** - 用 50 字以内概括文件内容
2. **提取关键点** - 列出 3-5 个核心要点
3. **智能问答** - 回答关于文件内容的问题
4. **推荐问题** - 建议你可能感兴趣的问题

### 示例场景

#### 📄 分析 PDF 文档
```
上传：product_manual.pdf
提问："这个产品的主要功能是什么？"
AI → 基于 PDF 内容给出准确答案
```

#### 📊 分析 Excel 数据
```
上传：sales_report.xlsx
提问："哪个季度的销售额最高？"
AI → 分析表格数据后回答
```

#### 📝 分析 Word 报告
```
上传：project_plan.docx
提问："项目的时间节点有哪些？"
AI → 提取文档中的时间信息
```

#### 💻 分析代码文件
```
上传：main.py
提问："这个函数的作用是什么？"
AI → 解释代码功能
```

---

## 🔧 高级配置

### 更换 AI 模型

编辑 `backend/services/ai_service.py`：

```python
self.model = "qwen-max"  # 更强大的模型
# 或
self.model = "qwen-turbo"  # 更快的响应
```

### 调整响应长度

```python
"max_tokens": 2000  # 增加或减少
```

### 修改温度参数

```python
"temperature": 0.7  # 0.3=更保守，1.0=更有创意
```

---

## ⚠️ 注意事项

1. **API 费用** - 通义千问按 token 计费，请留意用量
2. **内容长度** - 过长的文件会被截断（目前限制 8000 字符）
3. **网络要求** - 需要能访问阿里云 API

---

## 🆘 故障排查

### AI 服务未启用

检查日志：
```bash
tail -f backend/logs/sfc_bot_*.log
```

查看是否有 "AI 服务状态：未配置 API 密钥"

### API 调用失败

可能原因：
- API 密钥无效
- 网络问题
- 余额不足

解决：
1. 验证密钥是否正确
2. 检查网络连接
3. 查看阿里云控制台余额

---

**配置完成后，就可以享受智能文件分析功能了！** 🎉
