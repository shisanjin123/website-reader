@echo off
REM 启动前端服务 (Windows)

REM 检查 Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Node.js，请先安装 Node.js
    exit /b 1
)

REM 安装依赖
if not exist "node_modules" (
    echo 安装前端依赖...
    npm install
)

REM 启动开发服务器
echo 启动前端服务 http://localhost:5173
npm run dev
