# DeepSeek AI 镜头脚本分析 - 快速配置

## ⚠️ 安全提示

- **不要将 `.env` 文件提交到 Git**
- **定期更换 API 密钥**
- **不要在代码中硬编码密钥**

## 📝 配置步骤

### 1. 配置 `.env` 文件

编辑 `.env` 文件，填入您的 API 密钥：

```bash
# DeepSeek API 配置
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1

# 模型选择
LLM_MODEL=deepseek-chat
```

### 2. 获取 DeepSeek API 密钥

1. 访问 [DeepSeek Platform](https://platform.deepseek.com/)
2. 注册/登录账号
3. 进入 API Keys 页面
4. 创建新的 API Key
5. 复制密钥并填入 `.env` 文件

### 3. 安装依赖

```bash
pip install openai python-dotenv
```

### 4. 启动应用

```bash
python app.py
```

## 🎬 API 接口

### 单场景分析

**POST** `/api/analyze_scene`

```json
{
  "text": "场景文本内容...",
  "scene_index": 1
}
```

**响应**：

```json
{
  "success": true,
  "data": {
    "scene_index": 1,
    "shot_types": ["中景", "近景"],
    "movement": "推",
    "angle": "平视",
    "duration_suggestion": "约 8 秒",
    "emotion": "紧张",
    "reasoning": "场景包含对话和动作，建议使用中景...",
    "model": "deepseek"
  }
}
```

## 🔧 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | 必填 |
| `DEEPSEEK_BASE_URL` | API 基础 URL | `https://api.deepseek.com/v1` |
| `LLM_MODEL` | 模型名称 | `deepseek-chat` |
| `OPENAI_API_KEY` | OpenAI API 密钥（降级） | 可选 |
| `OPENAI_BASE_URL` | OpenAI 基础 URL | `https://api.openai.com/v1` |

## 🎯 测试步骤

1. 配置 `.env` 文件
2. 启动应用：`python app.py`
3. 访问 http://127.0.0.1:5000
4. 登录（demo/demo123）
5. 进入"AI转换"页面
6. 点击场景卡片上的"AI景别分析"按钮
7. 查看分析结果

## 📊 分析字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| `shot_types` | 推荐景别（可多选） | `["中景", "近景"]` |
| `movement` | 镜头运动 | `推/拉/摇/移/跟/无` |
| `angle` | 拍摄角度 | `平视/俯视/仰视` |
| `duration_suggestion` | 时长建议 | `约 8 秒` |
| `emotion` | 情绪基调 | `紧张/温馨/凄凉/激昂` |
| `reasoning` | 设计理由 | 详细说明 |

## 🚨 错误处理

- **未配置 API 密钥**：自动降级到规则分析
- **API 调用失败**：自动降级到规则分析
- **文本过长**：自动截取前 3000 字符
- **JSON 解析失败**：返回默认值

## 🔄 降级策略

1. **DeepSeek API**（优先）
2. **OpenAI API**（降级）
3. **规则分析**（最后）

## 📝 本地部署（Ollama）

如需使用本地模型：

```bash
# 安装 Ollama
winget install Ollama.Ollama

# 下载模型
ollama pull deepseek-r1:7b

# 配置 .env
DEEPSEEK_API_KEY=ollama
DEEPSEEK_BASE_URL=http://localhost:11434/v1
LLM_MODEL=deepseek-r1:7b
```

## 🔐 安全建议

1. **环境隔离**：开发/生产使用不同的 API Key
2. **使用限制**：设置 API 使用限额
3. **定期轮换**：定期更换 API 密钥
4. **访问控制**：限制 API Key 的访问范围

---

**Powered by DeepSeek** 🚀