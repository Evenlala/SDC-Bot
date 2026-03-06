# -*- coding: utf-8 -*-
"""
日志工具模块
提供统一的日志记录功能
"""
from loguru import logger
import sys
from pathlib import Path

def setup_logger(log_dir: Path, level: str = "INFO"):
    """
    配置日志记录器
    
    Args:
        log_dir: 日志存储目录
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR)
    """
    # 移除默认的 stderr 处理器
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )
    
    # 添加文件输出（按天轮转）
    logger.add(
        log_dir / "sfc_bot_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
        level=level,
        rotation="00:00",
        retention="7 days",  # 保留 7 天
        compression="zip"
    )
    
    return logger

# 创建默认 logger 实例
# 注意：实际使用时需要在 main.py 中调用 setup_logger
