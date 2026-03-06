@echo off
REM SFC-Bot Windows 快速启动脚本

echo 🤖 SFC-Bot 快速启动
echo ===================
echo.

REM 检查是否在正确目录
if not exist "backend\main.py" (
    echo ❌ 错误：请在 SFC-Bot 项目根目录运行此脚本
    exit /b 1
)

REM 启动后端
echo 📦 启动后端服务...
cd backend

if not exist "venv\Scripts\activate.bat" (
    echo ❌ 错误：未找到虚拟环境，请先运行：
    echo    python -m venv venv
    echo    venv\Scripts\activate
    echo    pip install -r requirements.txt
    exit /b 1
)

call venv\Scripts\activate.bat

REM 启动后端
echo ✅ 后端服务启动中... http://localhost:8001
start "SFC-Bot Backend" cmd /k "python main.py"

cd ..

REM 等待后端启动
timeout /t 3 /nobreak >nul

REM 启动前端
echo 📦 启动前端服务...
cd frontend

if not exist "node_modules" (
    echo ⚠️  前端依赖未安装，正在安装...
    call npm install
)

REM 启动前端
echo ✅ 前端服务启动中... http://localhost:5173
start "SFC-Bot Frontend" cmd /k "npm run dev"

cd ..

echo.
echo ===================
echo ✅ SFC-Bot 已启动！
echo.
echo 📱 前端：http://localhost:5173
echo 🔧 后端：http://localhost:8001
echo 📚 API 文档：http://localhost:8001/api/v1/docs
echo.
echo 关闭所有窗口以停止服务
echo.
pause
