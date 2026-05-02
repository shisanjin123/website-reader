@echo off
REM 启动后端服务 (Windows)

REM 检查 Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Python，请先安装 Python
    exit /b 1
)

REM 创建虚拟环境
if not exist "venv" (
    echo 创建 Python 虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装 Python 依赖...
pip install -r requirements.txt -q

REM 检查 .env 文件
if not exist ".env" (
    echo 提示: 请复制 .env.example 为 .env 并配置 DEEPSEEK_API_KEY
    copy .env.example .env
)

REM 加载环境变量
for /f "tokens=1,* delims==" %%a in (.env) do (
    if not "%%a"=="" if not "%%a"=="#" set "%%a=%%b"
)

REM 启动服务
echo 启动后端服务 http://localhost:8000
python main.py
