# -*- coding: utf-8 -*-
"""
SFC-Bot 配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent

# 上传文件存储目录
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# 日志目录
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 允许的文件类型
ALLOWED_EXTENSIONS = {
    # 文档
    '.txt', '.md', '.pdf', '.doc', '.docx',
    # 代码
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
    '.html', '.css', '.json', '.yaml', '.yml', '.xml',
    # 数据
    '.csv', '.xlsx', '.xls'
}

# 最大文件大小 (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

# API 配置
API_PREFIX = "/api/v1"

# CORS 配置（前端地址）
CORS_ORIGINS = [
    "http://localhost:5173",  # Vite 默认端口
    "http://localhost:3000",
    "http://127.0.0.1:5173",
]
