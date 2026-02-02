# Claude Agent 智能体应用

基于 Claude Agent SDK 构建的全栈 AI 智能体应用。

## 技术栈

- **后端**: Python 3.10+ + FastAPI
- **前端**: HTML + JavaScript + CSS
- **AI**: Claude Agent SDK

## 项目结构

```
claude-agent-app/
├── backend/
│   ├── main.py          # FastAPI 主应用
│   ├── agent.py         # Claude Agent 封装
│   └── requirements.txt # Python 依赖
├── frontend/
│   ├── index.html       # 主页面
│   ├── styles.css       # 样式
│   └── app.js           # 前端逻辑
└── README.md
```

## 快速开始

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 设置 Claude API Key

创建 `.env` 文件：

```bash
ANTHROPIC_API_KEY=your_api_key_here
```

### 3. 启动后端服务

```bash
python main.py
```

服务将运行在 `http://localhost:8000`

### 4. 打开前端页面

在浏览器中打开 `frontend/index.html`

## 功能特性

- ✅ 实时对话（WebSocket 流式输出）
- ✅ 会话管理
- ✅ 自定义工具支持
- ✅ 系统提示词配置
- ✅ 简洁美观的 UI
