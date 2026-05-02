#!/bin/bash
# 启动后端服务

# 检查是否安装了 Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python3，请先安装 Python"
    exit 1
fi

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate || . venv/Scripts/activate

# 安装依赖
echo "安装 Python 依赖..."
pip install -r requirements.txt -q

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "提示: 请复制 .env.example 为 .env 并配置 DEEPSEEK_API_KEY"
    cp .env.example .env
fi

# 加载环境变量
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# 启动服务
echo "启动后端服务 http://localhost:8000"
python main.py
