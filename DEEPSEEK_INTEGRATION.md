# DeepSeek AI 镜头景别分析功能

## 功能说明

在 AI 转换页面中，点击"AI景别分析"按钮，系统会自动调用 DeepSeek 大模型分析剧本场景，给出专业的镜头语言建议。

## 功能特点

- ✅ **DeepSeek 大模型** - 使用 DeepSeek API 进行智能分析
- ✅ **多维度分析** - 景别、运动、角度、情绪全方位分析
- ✅ **智能降级** - 无 API 时自动使用规则分析
- ✅ **本地支持** - 支持 Ollama 本地部署

## 分析内容

| 项目 | 说明 | 示例 |
|------|------|------|
| **推荐景别** | 远景/全景/中景/近景/特写 | 全景、中景、特写 |
| **镜头运动** | 推/拉/摇/移/跟/固定 | 摇镜头、移镜头 |
| **拍摄角度** | 俯拍/仰拍/平拍 | 仰拍、平拍 |
| **情绪基调** | 紧张/温馨/悬疑/史诗/轻松 | 紧张、温馨 |
| **景别变化** | 景别切换顺序 | 全景→中景→近景 |
| **分析理由** | 详细的分析说明 | "场景描述较多..." |

## 快速开始

### 1. 安装依赖

```bash
pip install openai python-dotenv
```

### 2. 配置 API 密钥

编辑 `.env` 文件：

```bash
# DeepSeek API（推荐）
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat

# OpenAI API（可选，降级方案）
# OPENAI_API_KEY=your-openai-api-key-here
```

### 3. 获取 DeepSeek API Key

1. 访问 [DeepSeek Platform](https://platform.deepseek.com/)
2. 注册/登录账号
3. 在 API Keys 页面创建新的 API Key
4. 复制 Key 并填入 `.env` 文件

### 4. 启动应用

```bash
python app.py
```

### 5. 测试功能

1. 访问 http://127.0.0.1:5000
2. 登录（demo/demo123）
3. 进入"AI转换"页面
4. 点击场景卡片上的"AI景别分析"按钮
5. 查看分析结果

## 本地部署方案（使用 Ollama）

如果你不想使用云端 API，可以使用 Ollama 在本地运行模型：

### 1. 安装 Ollama

```bash
# Windows: 从 https://ollama.com/download 下载安装
# 或使用 winget
winget install Ollama.Ollama
```

### 2. 下载模型

```bash
# 下载 DeepSeek R1 模型（推荐 7B 版本）
ollama pull deepseek-r1:7b

# 或者使用其他模型
ollama pull deepseek-coder:6.7b
ollama pull qwen2:7b
```

### 3. 启动 Ollama 服务

```bash
# Ollama 会自动在后台运行
# 默认端口 11434
```

### 4. 配置 .env

```bash
DEEPSEEK_API_KEY=ollama
DEEPSEEK_BASE_URL=http://localhost:11434/v1
LLM_MODEL=deepseek-r1:7b
```

### 5. 重启应用

```bash
python app.py
```

## API 接口

### 单场景分析

**POST** `/api/analyze_scene`

```json
// 请求
{
  "text": "场景文本内容...",
  "scene_index": 1
}

// 响应
{
  "success": true,
  "data": {
    "scene_index": 1,
    "shot_types": ["全景", "中景"],
    "movement": "摇镜头",
    "angle": "平拍",
    "emotion": "紧张",
    "transition": "全景→中景",
    "reason": "场景描述较多...",
    "model": "deepseek"
  }
}
```

### 批量分析

**POST** `/api/analyze_scenes`

```json
// 请求
{
  "scenes": [
    {"text": "场景1内容...", "index": 1},
    {"text": "场景2内容...", "index": 2},
    {"text": "场景3内容...", "index": 3}
  ]
}

// 响应
{
  "success": true,
  "data": [
    {/* 场景1分析结果 */},
    {/* 场景2分析结果 */},
    {/* 场景3分析结果 */}
  ]
}
```

## 提示词设计

### System Prompt

```system
你是一位专业的影视导演和剧本分析师，精通镜头语言和拍摄技巧。

请分析以下剧本片段，并给出专业的镜头语言建议。

输出格式要求（必须是JSON格式）：
{
    "shot_types": ["全景", "中景", "近景"],
    "movement": "摇镜头",
    "angle": "平拍",
    "emotion": "紧张",
    "transition": "全景→中景→近景",
    "reason": "详细的分析理由"
}

景别类型：
- 远景(ELS): 极远视角，展示宏大场景
- 全景(WS): 展示人物全身及环境
- 中景(MS): 膝盖以上，适合对话和动作
- 近景(CU): 胸部以上，突出表情
- 特写(ECU): 面部或局部细节

镜头运动：
- 推/拉/摇/移/跟/固定

拍摄角度：
- 俯拍/仰拍/平拍

情绪基调：
- 紧张/温馨/悬疑/史诗/轻松
```

## 常见问题

### 1. API 调用失败

**错误**: `请在 .env 文件中配置 DEEPSEEK_API_KEY`

**解决**: 检查 `.env` 文件中的 `DEEPSEEK_API_KEY` 是否正确配置，并确保没有空格或引号。

### 2. 模型响应超时

**解决**: 检查网络连接，或考虑使用本地部署方案。

### 3. 文本过长

**说明**: 系统会自动截断前 2000 字符进行分析，以保证响应速度。

### 4. 分析结果不准确

**说明**: 提示词已经优化，但如果结果仍不满意，可以：
- 调整 `temperature` 参数（当前为 0.3）
- 提供更多上下文信息
- 使用更大的模型

## 技术栈

- **后端**: Flask + Python
- **前端**: HTML/CSS/JavaScript
- **大模型**: DeepSeek API / OpenAI API / Ollama
- **依赖**: openai, python-dotenv

## 扩展功能

### 批量分析所有场景

在前端控制台运行：

```javascript
// 批量分析所有场景
const cards = document.querySelectorAll('.scene-card');
for (let card of cards) {
    const btn = card.querySelector('.shot-analysis-btn');
    if (btn) {
        await btn.click();
        await new Promise(r => setTimeout(r, 2000)); // 等待2秒
    }
}
```

### 导出分析结果

```javascript
// 收集所有分析结果
const results = [];
document.querySelectorAll('.shot-analysis-result').forEach(result => {
    if (result.innerHTML && result.style.display !== 'none') {
        results.push(result.innerHTML);
    }
});

// 复制到剪贴板
navigator.clipboard.writeText(JSON.stringify(results));
```

## 性能优化

1. **文本截断**: 最多分析前 2000 字符
2. **批量处理**: 场景过多时分批分析
3. **缓存结果**: 避免重复分析相同内容
4. **超时处理**: 设置合理的请求超时

## 安全建议

1. **密钥管理**: API Key 存储在 `.env` 文件中，不要提交到 Git
2. **环境隔离**: 开发和生产环境使用不同的 Key
3. **使用限制**: 设置 API 使用限额，避免意外超支
4. **日志脱敏**: 生产环境中移除敏感信息

## 支持

如有问题，请检查：
1. `.env` 文件配置是否正确
2. API Key 是否有效
3. 网络连接是否正常
4. 模型是否支持 JSON 输出

---

**Powered by DeepSeek** 🚀
