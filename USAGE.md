# 使用指南

## 目录

1. [快速开始](#快速开始)
2. [配置说明](#配置说明)
3. [API 文档](#api-文档)
4. [前端使用](#前端使用)
5. [开发指南](#开发指南)
6. [常见问题](#常见问题)

---

## 快速开始

### 1. 获取 API Key

1. 访问 [Anthropic 控制台](https://console.anthropic.com/)
2. 注册账号并登录
3. 前往 "Settings" → "API Keys"
4. 创建新的 API Key

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件，设置你的 API Key：

```env
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 4. 启动服务

#### 方式一：使用启动脚本（推荐）

```bash
./start.sh
```

#### 方式二：手动启动

```bash
cd backend
source venv/bin/activate  # 如果使用虚拟环境
python main.py
```

服务将运行在 `http://localhost:8000`

### 5. 使用前端

在浏览器中打开 `frontend/index.html`，开始对话！

---

## 配置说明

### 后端配置

在 `backend/.env` 文件中：

```env
# Anthropic API Key（必需）
ANTHROPIC_API_KEY=your_api_key_here

# Claude Code CLI 路径（可选，通常不需要）
CLAUDE_CLI_PATH=/path/to/claude
```

### 前端配置

在浏览器中点击设置按钮（⚙️），可以配置：

- **服务器地址**: WebSocket 服务地址
  - 本地开发: `ws://localhost:8000/ws/v1/chat`
  - 生产环境: `wss://your-domain.com/ws/v1/chat`

- **系统提示词**: 定义 AI 助手的角色和行为

---

## API 文档

### REST API

#### 1. 创建会话

```http
POST /api/v1/session
Content-Type: application/json

{
  "system_prompt": "你是一个友好的助手",
  "max_turns": 10
}
```

**响应**:
```json
{
  "session_id": "session_1",
  "message": "会话创建成功"
}
```

#### 2. 发送消息

```http
POST /api/v1/chat
Content-Type: application/json

{
  "prompt": "你好",
  "session_id": "session_1"
}
```

**响应**:
```json
{
  "response": "你好！有什么可以帮你的吗？",
  "session_id": "session_1"
}
```

#### 3. 列出会话

```http
GET /api/v1/sessions
```

**响应**:
```json
{
  "sessions": ["session_1", "session_2"],
  "count": 2
}
```

#### 4. 删除会话

```http
DELETE /api/v1/session/{session_id}
```

### WebSocket API

#### 连接

```
ws://localhost:8000/ws/v1/chat
```

#### 消息格式

**客户端 → 服务端**:

```json
{
  "type": "message",
  "data": {
    "prompt": "你好",
    "session_id": "session_1"
  }
}
```

**服务端 → 客户端**:

1. **会话确认**:
```json
{
  "type": "session",
  "data": {
    "session_id": "session_1"
  }
}
```

2. **流式响应块**:
```json
{
  "type": "chunk",
  "data": {
    "chunk": "你好",
    "partial": "你好！"
  }
}
```

3. **完整响应**:
```json
{
  "type": "response",
  "data": {
    "response": "你好！有什么可以帮你的吗？",
    "session_id": "session_1"
  }
}
```

4. **错误**:
```json
{
  "type": "error",
  "data": {
    "message": "错误描述"
  }
}
```

---

## 前端使用

### 基本操作

1. **发送消息**:
   - 在输入框中输入消息
   - 按 `Enter` 发送
   - 按 `Shift+Enter` 换行

2. **设置**:
   - 点击右上角 ⚙️ 按钮打开设置面板
   - 修改服务器地址和系统提示词
   - 点击外部区域关闭面板

3. **清空对话**:
   - 在设置面板中点击"清空对话"
   - 确认后清空所有消息

4. **重新连接**:
   - 在设置面板中点击"重新连接"
   - 手动断开并重新建立 WebSocket 连接

### 快捷键

- `Enter`: 发送消息
- `Shift+Enter`: 换行

---

## 开发指南

### 项目结构

```
claude-agent-app/
├── backend/              # 后端
│   ├── main.py          # FastAPI 主应用
│   ├── agent.py         # Claude Agent 封装
│   ├── requirements.txt # Python 依赖
│   └── .env.example     # 环境变量模板
├── frontend/            # 前端
│   ├── index.html       # 主页面
│   ├── styles.css       # 样式
│   └── app.js           # 前端逻辑
├── start.sh             # 启动脚本
├── test-api.py          # API 测试脚本
└── README.md            # 项目说明
```

### 后端开发

#### 添加自定义工具

在 `backend/agent.py` 中，使用 `@tool` 装饰器定义工具：

```python
from claude_agent_sdk import tool, create_sdk_mcp_server

@tool("search", "搜索信息", {"query": str})
async def search_tool(args):
    query = args['query']
    # 实现搜索逻辑
    return {
        "content": [
            {"type": "text", "text": f"搜索结果: {query}"}
        ]
    }

# 创建工具服务器
server = create_sdk_mcp_server(
    name="my-tools",
    version="1.0.0",
    tools=[search_tool]
)

# 添加到选项
options.mcp_servers = {"tools": server}
options.allowed_tools = ["mcp__tools__search"]
```

#### 添加 Hook

```python
from claude_agent_sdk import HookMatcher

async def my_hook(input_data, tool_use_id, context):
    # 实现钩子逻辑
    return {}

options.hooks = {
    "PreToolUse": [
        HookMatcher(matcher="Bash", hooks=[my_hook]),
    ]
}
```

### 前端开发

#### 修改样式

编辑 `frontend/styles.css`，支持 CSS 变量：

```css
:root {
    --primary-color: #6366f1;
    --bg-color: #f8fafc;
    /* ... */
}
```

#### 扩展功能

编辑 `frontend/app.js`，`ClaudeChat` 类提供了以下方法：

- `sendMessage()`: 发送消息
- `addMessage()`: 添加消息
- `connect()`: 连接 WebSocket
- `saveSettings()`: 保存设置

---

## 常见问题

### 1. 连接失败

**问题**: 前端无法连接到服务器

**解决方案**:
- 确认后端服务已启动（访问 http://localhost:8000）
- 检查 WebSocket 地址是否正确
- 查看浏览器控制台错误信息

### 2. API Key 错误

**问题**: 提示 API Key 无效

**解决方案**:
- 确认 `.env` 文件中的 API Key 正确
- 检查 API Key 是否有足够的额度
- 尝试重新生成 API Key

### 3. 依赖安装失败

**问题**: pip install 失败

**解决方案**:
- 使用虚拟环境: `python3 -m venv venv`
- 升级 pip: `pip install --upgrade pip`
- 尝试使用国内镜像: `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

### 4. Python 版本不兼容

**问题**: 提示需要 Python 3.10+

**解决方案**:
```bash
# 检查 Python 版本
python3 --version

# 安装 Python 3.10+ (Ubuntu/Debian)
sudo apt update
sudo apt install python3.10

# 使用 pyenv 安装多版本 Python
curl https://pyenv.run | bash
pyenv install 3.10.0
pyenv global 3.10.0
```

### 5. 响应速度慢

**问题**: AI 响应缓慢

**解决方案**:
- 检查网络连接
- 尝试减少 `max_turns` 值
- 优化系统提示词，避免过于复杂的指令

---

## 进阶主题

### 部署到生产环境

#### 使用 Docker

创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
COPY frontend/ ./frontend/

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

构建并运行：

```bash
docker build -t claude-agent .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY=your_key claude-agent
```

#### 使用 systemd 服务

创建 `/etc/systemd/system/claude-agent.service`:

```ini
[Unit]
Description=Claude Agent API Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/claude-agent-app/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable claude-agent
sudo systemctl start claude-agent
```

### 性能优化

1. **启用缓存**: 使用 Redis 缓存会话数据
2. **负载均衡**: 使用 Nginx 反向代理
3. **数据库集成**: 持久化会话历史
4. **CDN 加速**: 前端资源使用 CDN

---

## 支持

- Claude Agent SDK 文档: https://platform.claude.com/docs/en/agent-sdk/python
- FastAPI 文档: https://fastapi.tiangolo.com/
- 问题反馈: 在项目 GitHub 仓库提交 Issue
