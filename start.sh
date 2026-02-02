#!/bin/bash

# Claude Agent 应用启动脚本

set -e

echo "🚀 启动 Claude Agent 应用..."

# 检查 Python 版本
if ! python3 --version &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "📦 Python 版本: $PYTHON_VERSION"

# 检查是否满足最低版本要求 (3.10+)
if [ "$(printf '%s\n' "3.10" "$PYTHON_VERSION" | sort -V | head -n1)" != "3.10" ]; then
    echo "❌ 错误: 需要 Python 3.10 或更高版本"
    exit 1
fi

# 进入后端目录
cd backend

# 检查是否安装了依赖
if [ ! -d "venv" ]; then
    echo "📥 创建虚拟环境..."
    python3 -m venv venv
fi

echo "📦 激活虚拟环境..."
source venv/bin/activate

echo "📥 安装依赖..."
pip install -q -r requirements.txt

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "⚠️  警告: 未找到 .env 文件"
    if [ -f ".env.example" ]; then
        echo "📋 从 .env.example 创建 .env 文件..."
        cp .env.example .env
        echo "❗ 请编辑 backend/.env 文件并设置你的 ANTHROPIC_API_KEY"
        echo ""
        read -p "按 Enter 继续（确保已设置 API Key）..."
    else
        echo "❌ 错误: 未找到 .env.example 文件"
        exit 1
    fi
fi

# 检查 API Key
if ! grep -q "^ANTHROPIC_API_KEY=" .env || grep -q "^ANTHROPIC_API_KEY=your_api_key_here" .env; then
    echo "❌ 错误: 请在 .env 文件中设置有效的 ANTHROPIC_API_KEY"
    exit 1
fi

echo ""
echo "✅ 环境检查完成！"
echo ""
echo "🌐 后端服务将运行在: http://localhost:8000"
echo "📄 API 文档: http://localhost:8000/docs"
echo "💬 WebSocket: ws://localhost:8000/ws/v1/chat"
echo ""
echo "💡 提示: 在浏览器中打开 frontend/index.html 开始使用"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 启动应用
echo "🚀 启动 FastAPI 服务器..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
