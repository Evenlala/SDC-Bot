#!/usr/bin/env python3
"""
RAG Bot 快速启动脚本
用于一键启动后端和前端服务
"""
import os
import sys
import subprocess
from pathlib import Path

def check_python():
    """检查 Python 版本"""
    try:
        version = subprocess.check_output(['python3', '--version'], text=True)
        print(f"✓ Python: {version.strip()}")
        return True
    except Exception as e:
        print(f"✗ Python 检查失败：{e}")
        return False

def check_node():
    """检查 Node.js 版本"""
    try:
        version = subprocess.check_output(['node', '--version'], text=True)
        print(f"✓ Node.js: {version.strip()}")
        return True
    except Exception as e:
        print(f"✗ Node.js 检查失败：{e}")
        return False

def setup_backend():
    """设置后端环境"""
    print("\n🔧 设置后端环境...")
    
    backend_dir = Path(__file__).parent / "backend"
    venv_dir = backend_dir / "venv"
    
    # 创建虚拟环境
    if not venv_dir.exists():
        print("创建虚拟环境...")
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    
    # 激活虚拟环境并安装依赖
    pip_path = venv_dir / "bin" / "pip" if os.name != "nt" else venv_dir / "Scripts" / "pip"
    
    print("安装依赖...")
    subprocess.run([str(pip_path), "install", "-r", str(backend_dir / "requirements.txt")], check=True)
    
    print("✓ 后端环境设置完成")

def setup_frontend():
    """设置前端环境"""
    print("\n🔧 设置前端环境...")
    
    frontend_dir = Path(__file__).parent / "frontend"
    
    if not (frontend_dir / "node_modules").exists():
        print("安装前端依赖...")
        subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
    
    print("✓ 前端环境设置完成")

def start_backend():
    """启动后端服务"""
    print("\n🚀 启动后端服务...")
    
    backend_dir = Path(__file__).parent / "backend"
    venv_dir = backend_dir / "venv"
    python_path = venv_dir / "bin" / "python" if os.name != "nt" else venv_dir / "Scripts" / "python"
    
    subprocess.run([str(python_path), "main.py"], cwd=backend_dir)

def start_frontend():
    """启动前端服务"""
    print("\n🚀 启动前端服务...")
    
    frontend_dir = Path(__file__).parent / "frontend"
    subprocess.run(["npm", "run", "dev"], cwd=frontend_dir)

def main():
    print("=" * 60)
    print("🤖 RAG Bot 快速启动")
    print("=" * 60)
    
    # 检查环境
    if not check_python():
        print("\n请先安装 Python 3.9+")
        sys.exit(1)
    
    if not check_node():
        print("\n请先安装 Node.js 18+")
        sys.exit(1)
    
    # 询问是否首次运行
    first_run = input("\n是否首次运行？(y/n): ").lower().strip() == 'y'
    
    if first_run:
        setup_backend()
        setup_frontend()
    
    # 检查 API 密钥
    env_file = Path(__file__).parent / "backend" / ".env"
    if not env_file.exists():
        print("\n⚠️  未找到 .env 文件，请配置 API 密钥")
        print(f"   创建文件：{env_file}")
        print("   添加：DASHSCOPE_API_KEY=your_key_here")
    
    print("\n" + "=" * 60)
    print("启动说明:")
    print("1. 打开两个终端窗口")
    print("2. 终端 1: 运行 ./start.sh backend")
    print("3. 终端 2: 运行 ./start.sh frontend")
    print("4. 访问：http://localhost:5173")
    print("=" * 60)

if __name__ == "__main__":
    main()
