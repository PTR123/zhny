#!/bin/bash
# 智慧农业管理系统 - 前端启动脚本

echo "======================================"
echo "  智慧农业管理系统 - 前端服务"
echo "======================================"

# 进入前端目录
cd "$(dirname "$0")"

echo "当前目录: $(pwd)"
echo ""

# 获取后端API地址
if [ -z "$VITE_API_BASE_URL" ]; then
    # 获取本机IP
    LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "localhost")
    export VITE_API_BASE_URL="http://$LOCAL_IP:8000/api/v1"
fi

echo "后端API地址: $VITE_API_BASE_URL"
echo ""

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo "安装依赖..."
    npm install
fi

echo "正在启动前端服务..."
echo "======================================"
echo ""

npm run dev
