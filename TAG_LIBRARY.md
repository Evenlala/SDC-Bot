# 📑 SFC-Bot 标签库功能文档

## 功能概述

标签库功能为 SFC-Bot 添加了智能文档分类和检索能力，支持：

- ✅ **自动标签提取**：上传文件时自动分析内容，提取标签
- ✅ **预定义标签体系**：法律领域专业标签分类
- ✅ **标签搜索**：按标签筛选和检索文档
- ✅ **标签管理 API**：增删改查标签
- ✅ **前端标签管理器**：可视化标签操作界面

---

## 标签分类体系

### 1. 案件类型（case_type）

| 标签 | 关键词 | 说明 |
|------|--------|------|
| `interlocutory` | interlocutory, preliminary, interim, procedural, costs, directions | 临时申请、程序性裁决 |
| `ruling` | ruling, order, decision on | 裁决 |
| `determination` | determination, findings, conclusion, final | 最终决定 |
| `decision` | decision, judgment | 判决 |

### 2. 年份（year）

自动从文件名和内容中提取年份，如 `2021`, `2022`, `2023` 等

### 3. 案件编号（case_number）

识别案件编号，如：
- `2021-3` → SFAT 2021-3
- `2022_4` → SFAT 2022_4

### 4. 主题（topic）

| 标签 | 关键词 | 说明 |
|------|--------|------|
| `disciplinary` | disciplinary, sanction, penalty, misconduct | 纪律处分 |
| `fit_and_proper` | fit and proper, not fit, proper person | 适当人选 |
| `asset_freeze` | freeze, restraint order, asset | 资产冻结 |
| `costs` | costs, expenses, legal fees | 讼费 |
| `evidence` | evidence, witness, expert, testimony | 证据 |
| `jurisdiction` | jurisdiction, powers, section 194/204/205 | 管辖权 |
| `insider_trading` | insider trading, inside information | 内幕交易 |
| `listing` | listing, sponsor, due diligence, ipo | 上市 |
| `anonymity` | anonymity, in camera, confidential | 匿名 |
| `procedural` | procedure, practice direction, timeline | 程序 |

### 5. 机构（institution）

| 标签 | 关键词 |
|------|--------|
| `sfat` | sfat, securities and futures appeals tribunal |
| `sfc` | sfc, securities and futures commission |
| `mmt` | mmt, market misconduct tribunal |
| `court` | court, high court, court of first instance |

### 6. 当事人类型（party_type）

| 标签 | 关键词 |
|------|--------|
| `individual` | mr., ms., mrs., dr. |
| `corporation` | ltd, limited, inc., corp., company |
| `regulated_person` | licensed corporation, licensed representative |

---

## API 使用指南

### 1. 获取所有标签

```bash
# 获取所有标签
curl http://localhost:8001/api/v1/tags

# 获取指定分类的标签
curl "http://localhost:8001/api/v1/tags?category=case_type"
```

**响应示例**：
```json
{
  "total_tags": 29,
  "total_files": 43,
  "categories": {
    "case_type": ["ruling", "decision", "determination", "interlocutory"],
    "year": ["2021", "2022", "2023"],
    "institution": ["sfat", "sfc", "mmt", "court"]
  },
  "tag_counts": {
    "case_type:ruling": 12,
    "institution:sfat": 27
  }
}
```

### 2. 按标签搜索

```bash
curl -X POST http://localhost:8001/api/v1/tags/search \
  -H "Content-Type: application/json" \
  -d '{
    "tags": ["case_type:interlocutory", "year:2021"],
    "match_all": false
  }'
```

**参数说明**：
- `tags`: 标签列表
- `match_all`: 
  - `false` (OR) - 匹配任一标签
  - `true` (AND) - 必须匹配所有标签

**响应示例**：
```json
{
  "count": 9,
  "match_mode": "OR",
  "results": [
    {
      "file_id": "SFAT 2022-5-Ruling_extracted.txt_...",
      "filename": "SFAT 2022-5-Ruling_extracted.txt",
      "tags": ["case_type:interlocutory", "year:2022", ...],
      "matched_tags": ["case_type:interlocutory"],
      "match_score": 1
    }
  ]
}
```

### 3. 获取文件标签

```bash
curl http://localhost:8001/api/v1/tags/file/SFAT%202021-3-Ruling.pdf_1772610984.9129922
```

### 4. 手动添加标签

```bash
curl -X POST http://localhost:8001/api/v1/tags/file/{file_id}/add \
  -H "Content-Type: application/json" \
  -d '{"file_id": "...", "tags": ["important", "review-needed"]}'
```

手动添加的标签会自动添加 `manual:` 前缀。

### 5. 移除文件标签

```bash
curl -X DELETE http://localhost:8001/api/v1/tags/file/{file_id}/remove/case_type:ruling
```

### 6. 获取标签建议

```bash
curl "http://localhost:8001/api/v1/tags/suggest?query=interlocutory"
```

---

## 前端使用

### 标签管理器组件

在 `App.jsx` 中已集成 `TagManager` 组件：

```jsx
<TagManager 
  onTagSelect={(tag) => console.log('选中标签:', tag)}
  onTagSearch={(results) => console.log('搜索结果:', results)}
/>
```

**功能**：
- 📊 显示所有标签分类和统计
- 🔍 标签搜索建议
- ✅ 多标签选择（支持 AND/OR 模式）
- 🏷️ 点击标签快速筛选

---

## 实际应用场景

### 场景 1：查找所有 2021 年的临时申请裁决

```bash
curl -X POST http://localhost:8001/api/v1/tags/search \
  -H "Content-Type: application/json" \
  -d '{
    "tags": ["case_type:interlocutory", "year:2021"],
    "match_all": true
  }'
```

### 场景 2：查找所有涉及讼费的案件

```bash
curl -X POST http://localhost:8001/api/v1/tags/search \
  -H "Content-Type: application/json" \
  -d '{
    "tags": ["topic:costs"],
    "match_all": false
  }'
```

### 场景 3：查找 MMT 相关的程序性裁决

```bash
curl -X POST http://localhost:8001/api/v1/tags/search \
  -H "Content-Type: application/json" \
  -d '{
    "tags": ["institution:mmt", "case_type:interlocutory"],
    "match_all": true
  }'
```

---

## 重新生成标签

如需为现有文件重新生成标签，运行：

```bash
cd backend
source venv/bin/activate
python rebuild_tags.py
```

---

## 扩展标签体系

编辑 `backend/services/tag_service.py` 中的标签词典：

```python
# 添加新的主题标签
TOPIC_TAGS = {
    "new_topic": ["keyword1", "keyword2", "keyword3"],
    # ...
}

# 添加新的机构标签
INSTITUTION_TAGS = {
    "new_institution": ["institution name", "abbreviation"],
    # ...
}
```

---

## 性能优化建议

1. **标签缓存**：热门标签可以缓存在内存中
2. **增量更新**：文件上传时只更新该文件的标签
3. **批量操作**：支持批量添加/移除标签
4. **标签云**：前端显示热门标签云

---

## 后续优化方向

1. **AI 标签推荐**：使用 AI 模型自动推荐标签
2. **标签层级**：支持父子标签（如 `topic:procedural → interlocutory`）
3. **标签权重**：根据标签出现频率计算权重
4. **标签关联**：发现标签之间的关联关系
5. **向量标签**：结合向量搜索，支持语义标签匹配

---

**版本**: v1.4.0  
**更新日期**: 2026-03-06  
**作者**: SFC-Bot Team
