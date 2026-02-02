# 项目结构说明

```
claude-agent-app/
│
├── README.md                    # 项目说明
├── USAGE.md                     # 详细使用指南
├── .gitignore                   # Git 忽略文件
├── PROJECT_STRUCTURE.md         # 本文件 - 项目结构说明
│
├── start.sh                     # 快速启动脚本 ⭐
├── test-api.py                  # API 测试脚本
│
├── backend/                     # 后端服务
│   ├── main.py                  # FastAPI 主应用
│   │   └── 功能：
│   │       - REST API 路由
│   │       - WebSocket 路由
│   │       - CORS 配置
│   │       - 会话管理
│   │
│   ├── agent.py                 # Claude Agent 封装 ⭐
│   │   └── 功能：
│   │       - ClaudeAgent 类（核心客户端）
│   │       - AgentSessionManager（会话管理器）
│   │       - 消息流式处理
│   │       - 错误处理
│   │
│   ├── requirements.txt         # Python 依赖列表
│   ├── .env.example             # 环境变量模板
│   └── .env                     # 环境变量（需自行创建）⚠️
│
└── frontend/                    # 前端界面
    ├── index.html               # 主页面结构
    │   └包含：
    │       - 聊天消息区域
    │       - 输入框
    │       - 设置面板
    │
    ├── styles.css               # 样式表
    │   └特性：
    │       - 响应式设计
    │       - 渐变背景
    │       - 动画效果
    │       - 自定义滚动条
    │
    └── app.js                   # 前端 JavaScript 逻辑 ⭐
        └功能：
            - WebSocket 连接管理
            - 消息发送与接收
            - 流式响应处理
            - 设置面板交互
            - 本地存储持久化
```

## 核心文件说明

### ⭐ 核心文件

| 文件 | 说明 | 重要程度 |
|------|------|----------|
| `backend/agent.py` | Claude Agent SDK 封装，实现与 AI 的交互 | ⭐⭐⭐ |
| `backend/main.py` | FastAPI 主应用，提供 API 接口 | ⭐⭐⭐ |
| `frontend/app.js` | 前端逻辑，实现用户界面交互 | ⭐⭐⭐ |
| `start.sh` | 一键启动脚本，自动配置环境 | ⭐⭐ |

### ⚠️ 配置文件

| 文件 | 说明 | 操作 |
|------|------|------|
| `backend/.env` | 环境变量配置 | **需要创建**，设置 API Key |
| `backend/.env.example` | 环境变量模板 | 复制为 `.env` 后修改 |

### 📚 文档文件

| 文件 | 说明 |
|------|------|
| `README.md` | 项目简介和快速开始 |
| `USAGE.md` | 详细使用指南 |
| `PROJECT_STRUCTURE.md` | 本文件，项目结构说明 |

### 🧪 测试文件

| 文件 | 说明 |
|------|------|
| `test-api.py` | API 接口测试脚本 |

---

## 工作流程

### 1. 用户消息流程

```
用户输入 (index.html + app.js)
    ↓
WebSocket 连接 (ws://localhost:8000/ws/v1/chat)
    ↓
FastAPI 路由 (main.py → websocket_chat)
    ↓
Claude Agent (agent.py → ClaudeAgent.query_stream)
    ↓
Claude API (Anthropic 服务)
    ↓
流式响应返回
    ↓
前端实时更新界面
```

### 2. REST API 流程

```
HTTP 请求 (REST API)
    ↓
FastAPI 路由 (main.py)
    ↓
Claude Agent (agent.py)
    ↓
Claude API
    ↓
HTTP 响应返回
```

---

## 关键技术点

### 后端技术栈

1. **FastAPI**: 高性能 Web 框架
   - 自动 API 文档 (`/docs`)
   - 异步支持
   - 类型安全

2. **Claude Agent SDK**: Anthropic 官方 SDK
   - 简化 Claude API 调用
   - 支持自定义工具
   - 流式响应

3. **WebSocket**: 实时双向通信
   - 流式消息推送
   - 低延迟

### 前端技术栈

1. **原生 JavaScript**: 无框架依赖
   - WebSocket 客户端
   - DOM 操作
   - 本地存储

2. **CSS3**: 现代样式
   - Flexbox 布局
   - CSS 变量
   - 动画效果

---

## 扩展点

### 后端扩展

1. **自定义工具** (`backend/agent.py`)
   ```python
   @tool("my_tool", "工具描述", {"param": str})
   async def my_tool(args):
       return {"content": [...]}
   ```

2. **中间件** (`backend/main.py`)
   - 认证中间件
   - 日志中间件
   - 限流中间件

3. **数据库集成**
   - 会话持久化
   - 用户管理
   - 消息历史

### 前端扩展

1. **新功能**
   - 多语言支持
   - 深色模式
   - 导出对话

2. **UI 组件**
   - 消息搜索
   - 对话归档
   - 语音输入

---

## 环境要求

### 后端

- Python 3.10+
- pip
- Anthropic API Key

### 前端

- 现代浏览器（Chrome、Firefox、Safari、Edge）
- WebSocket 支持

---

## 开发建议

### 后端开发

1. 使用虚拟环境隔离依赖
2. 遵循 FastAPI 最佳实践
3. 编写单元测试
4. 使用类型提示

### 前端开发

1. 保持代码模块化
2. 优化 WebSocket 连接管理
3. 添加错误处理
4. 支持离线模式

---

## 常见修改场景

| 需求 | 修改文件 |
|------|----------|
| 修改系统提示词 | `frontend/index.html` 或 API 请求 |
| 添加新 API 路由 | `backend/main.py` |
| 自定义 AI 工具 | `backend/agent.py` |
| 修改界面样式 | `frontend/styles.css` |
| 添加前端功能 | `frontend/app.js` |
| 修改默认端口 | `backend/main.py` 和 `start.sh` |

---

## 部署检查清单

- [ ] 设置 `ANTHROPIC_API_KEY`
- [ ] 安装所有依赖
- [ ] 测试 API 接口 (`test-api.py`)
- [ ] 配置生产环境变量
- [ ] 设置反向代理（Nginx）
- [ ] 配置 HTTPS
- [ ] 设置日志记录
- [ ] 配置监控和告警

---

## 技术支持

- Claude Agent SDK: https://github.com/anthropics/claude-agent-sdk-python
- FastAPI 文档: https://fastapi.tiangolo.com/
- WebSocket API: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket
