#!/bin/bash
# 智慧农业管理系统 - 后端启动脚本
# 支持外部设备访问（监听 0.0.0.0）

echo "======================================"
echo "  智慧农业管理系统 - 后端服务"
echo "======================================"

# 获取本机IP地址
LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}' || echo "127.0.0.1")
PORT=8000

echo ""
echo "启动配置:"
echo "  监听地址: 0.0.0.0:$PORT"
echo "  本机IP: $LOCAL_IP"
echo "  访问地址: http://$LOCAL_IP:$PORT"
echo "  API文档: http://$LOCAL_IP:$PORT/api/v1/docs"
echo ""

# 进入后端目录（脚本所在目录）
cd "$(dirname "$0")"

echo "当前目录: $(pwd)"
echo ""

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "提示: 未找到虚拟环境，使用系统Python"
fi

# 如果虚拟环境存在则激活
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "已激活虚拟环境"
fi

# 启动服务
echo ""
echo "正在启动后端服务..."
echo "按 Ctrl+C 停止服务"
echo "======================================"
echo ""

python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload
