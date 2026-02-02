# 🚀 快速入门指南

## 三步启动，5 分钟开始使用

### 第 1 步：获取 API Key（2 分钟）

1. 访问 https://console.anthropic.com/
2. 注册并登录账号
3. 前往 Settings → API Keys
4. 创建新的 API Key，复制保存

### 第 2 步：配置并启动（3 分钟）

```bash
# 进入项目目录
cd /root/clawd/claude-agent-app

# 运行启动脚本（自动安装依赖）
./start.sh
```

首次运行时：
- 脚本会创建虚拟环境
- 安装所需依赖
- 提示你设置 API Key

设置 API Key：

```bash
cd backend
cp .env.example .env

# 编辑 .env 文件
nano .env  # 或使用你喜欢的编辑器
```

在 `.env` 文件中：

```env
ANTHROPIC_API_KEY=sk-ant-xxxxx...  # 粘贴你的 API Key
```

### 第 3 步：开始对话

1. 在浏览器中打开 `frontend/index.html`
2. 等待连接状态显示为"已连接"（绿色）
3. 在输入框中输入消息，按 Enter 发送
4. 享受与 Claude 的对话！🎉

---

## 📦 手动启动（可选）

如果你不想使用启动脚本，可以手动操作：

```bash
# 1. 进入后端目录
cd backend

# 2. 创建并激活虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
nano .env  # 设置 ANTHROPIC_API_KEY

# 5. 启动服务
python main.py
```

服务地址：http://localhost:8000

---

## ✅ 验证安装

运行测试脚本：

```bash
python test-api.py
```

如果看到所有测试通过，说明安装成功！

---

## 💡 下一步

- 📖 阅读 [USAGE.md](USAGE.md) 了解详细功能
- 🔍 查看 [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) 了解项目结构
- 🎨 自定义前端样式（`frontend/styles.css`）
- 🛠️ 添加自定义工具（`backend/agent.py`）

---

## ❓ 遇到问题？

### "未找到 Python 3.10+"

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install python3.10

# macOS (使用 Homebrew)
brew install python@3.10
```

### "pip install 失败"

```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### "连接失败"

1. 确认后端服务已启动（访问 http://localhost:8000）
2. 检查 API Key 是否正确
3. 查看浏览器控制台错误信息

---

## 🎯 常用命令

```bash
# 启动服务
./start.sh

# 测试 API
python test-api.py

# 停止服务（在启动脚本运行时）
Ctrl + C

# 查看日志
tail -f backend/logs/app.log  # 如果有日志配置
```

---

祝使用愉快！🎉
