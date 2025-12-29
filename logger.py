"""日志模块 - 提供系统日志功能"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


class Logger:
    """日志管理器"""

    def __init__(self, name: str = 'process_card_system', log_dir: str = 'logs'):
        """
        初始化日志器
        :param name: 日志器名称
        :param log_dir: 日志文件目录
        """
        self.log_dir = log_dir
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # 避免重复添加处理器
        if not self.logger.handlers:
            self._setup_handlers()

    def _setup_handlers(self):
        """设置日志处理器"""
        # 创建日志目录
        os.makedirs(self.log_dir, exist_ok=True)

        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # 文件处理器 - 所有日志
        all_log_file = os.path.join(self.log_dir, 'system.log')
        file_handler = RotatingFileHandler(
            all_log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        # 错误日志文件
        error_log_file = os.path.join(self.log_dir, 'error.log')
        error_handler = RotatingFileHandler(
            error_log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        self.logger.addHandler(error_handler)

    def debug(self, message: str):
        """记录调试信息"""
        self.logger.debug(message)

    def info(self, message: str):
        """记录信息"""
        self.logger.info(message)

    def warning(self, message: str):
        """记录警告"""
        self.logger.warning(message)

    def error(self, message: str, exc_info=False):
        """记录错误"""
        self.logger.error(message, exc_info=exc_info)

    def critical(self, message: str, exc_info=False):
        """记录严重错误"""
        self.logger.critical(message, exc_info=exc_info)

    def log_operation(self, operation: str, user: str, details: str = ''):
        """
        记录操作日志
        :param operation: 操作类型（如：登录、添加卡片、删除卡片等）
        :param user: 操作用户
        :param details: 操作详情
        """
        message = f"[操作日志] {operation} - 用户: {user}"
        if details:
            message += f" - 详情: {details}"
        self.info(message)


# 全局日志实例
logger = Logger()

