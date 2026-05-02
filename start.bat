@echo off
setlocal

echo ===================================
echo       网站解读器 Website Reader
echo ===================================
echo.

REM 检查 Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Python，请先安装 Python 3.8+
    exit /b 1
)

REM 检查 Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Node.js，请先安装 Node.js 16+
    exit /b 1
)

REM 启动后端
echo 启动后端服务...
cd backend
if not exist "venv" (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt -q

REM 检查 .env
if not exist ".env" (
    echo.
    echo 提示: 请配置 DeepSeek API Key
    echo 复制 backend\.env.example 为 backend\.env 并填入 API Key
    echo.
    copy .env.example .env
)

REM 加载环境变量
for /f "tokens=1,* delims==" %%a in (.env) do (
    if not "%%a"=="" if not "%%a"=="#" set "%%a=%%b"
)

REM 启动后端（新窗口）
start "Backend" python main.py
cd ..

REM 等待后端启动
timeout /t 2 /nobreak >nul

REM 启动前端
echo.
echo 启动前端服务...
cd frontend
if not exist "node_modules" (
    npm install -q
)
start "Frontend" npm run dev
cd ..

echo.
echo ===================================
echo   服务已启动！
echo   前端: http://localhost:5173
echo   后端: http://localhost:8000
echo   API 文档: http://localhost:8000/docs
echo ===================================
echo.
echo 关闭此窗口不会停止服务
echo 请手动关闭 Backend 和 Frontend 窗口来停止服务

endlocal
