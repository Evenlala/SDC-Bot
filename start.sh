#!/bin/bash
# RAG Bot 启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo "========================================"
echo "🤖 RAG Bot 启动脚本"
echo "========================================"

# 检查命令
case "${1:-}" in
    backend)
        echo "启动后端服务..."
        cd "$BACKEND_DIR"
        
        # 激活虚拟环境
        if [ -d "venv" ]; then
            source venv/bin/activate
        else
            echo "❌ 虚拟环境不存在，请先运行：python3 -m venv venv"
            exit 1
        fi
        
        # 启动
        python main.py
        ;;
    
    frontend)
        echo "启动前端服务..."
        cd "$FRONTEND_DIR"
        
        # 检查 node_modules
        if [ ! -d "node_modules" ]; then
            echo "❌ 前端依赖未安装，请先运行：npm install"
            exit 1
        fi
        
        # 启动
        npm run dev
        ;;
    
    setup)
        echo "设置环境..."
        
        # 后端
        echo "设置后端..."
        cd "$BACKEND_DIR"
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
        
        # 前端
        echo "设置前端..."
        cd "$FRONTEND_DIR"
        npm install
        
        echo "✅ 环境设置完成"
        ;;
    
    *)
        echo "用法：$0 {backend|frontend|setup}"
        echo ""
        echo "命令说明:"
        echo "  backend   - 启动后端服务"
        echo "  frontend  - 启动前端服务"
        echo "  setup     - 初始化环境（首次运行）"
        echo ""
        echo "快速开始:"
        echo "  1. $0 setup          # 首次运行"
        echo "  2. $0 backend &      # 后台启动后端"
        echo "  3. $0 frontend       # 启动前端"
        echo "  4. 访问 http://localhost:5173"
        ;;
esac
