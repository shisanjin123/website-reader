#!/bin/bash
# 网站解读器 - 启动脚本

echo "==================================="
echo "       网站解读器 Website Reader"
echo "==================================="
echo ""

# 检查是否安装了必要的工具
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python3，请先安装 Python 3.8+"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "错误: 未找到 Node.js，请先安装 Node.js 16+"
    exit 1
fi

# 启动后端（后台运行）
echo "启动后端服务..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate || . venv/Scripts/activate
pip install -r requirements.txt -q

# 检查 .env 配置
if [ ! -f ".env" ]; then
    echo ""
    echo "提示: 请配置 DeepSeek API Key"
    echo "复制 backend/.env.example 为 backend/.env 并填入 API Key"
    echo ""
    cp .env.example .env
fi

# 加载环境变量
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# 启动后端
python main.py &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 2

# 启动前端
echo ""
echo "启动前端服务..."
cd frontend
if [ ! -d "node_modules" ]; then
    npm install -q
fi
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "==================================="
echo "  服务已启动！"
echo "  前端: http://localhost:5173"
echo "  后端: http://localhost:8000"
echo "  API 文档: http://localhost:8000/docs"
echo "==================================="
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
