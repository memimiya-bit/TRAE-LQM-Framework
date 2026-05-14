"""日志工具模块 - 规范化日志系统"""
import logging
import os
import json
from datetime import datetime
from typing import Optional, Dict, Any
from config.settings import settings

class JsonFormatter(logging.Formatter):
    """JSON格式日志格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录为JSON"""
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "thread": record.threadName,
            "process": record.processName
        }
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        if hasattr(record, "extra"):
            log_data.update(record.extra)
        
        return json.dumps(log_data, ensure_ascii=False)

class ColoredFormatter(logging.Formatter):
    """带颜色的控制台日志格式化器"""
    
    COLORS = {
        "DEBUG": "\033[94m",
        "INFO": "\033[92m",
        "WARNING": "\033[93m",
        "ERROR": "\033[91m",
        "CRITICAL": "\033[95m",
        "RESET": "\033[0m"
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录并添加颜色"""
        color = self.COLORS.get(record.levelname, "")
        reset = self.COLORS["RESET"]
        
        record.levelname = f"{color}{record.levelname}{reset}"
        
        return super().format(record)

class Logger:
    """规范化日志记录器"""
    
    def __init__(self, name: str = "lqm-framework"):
        self._logger = logging.getLogger(name)
        self._logger.setLevel(getattr(logging, settings.LOG_LEVEL))
        self._setup_handlers()
    
    def _setup_handlers(self):
        """设置日志处理器"""
        if self._logger.handlers:
            return
        
        # 创建日志目录
        log_dir = os.path.dirname(settings.LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 控制台处理器 - 使用彩色格式
        console_formatter = ColoredFormatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(console_formatter)
        self._logger.addHandler(console_handler)
        
        # 文件处理器 - 使用JSON格式
        file_formatter = JsonFormatter()
        file_handler = logging.FileHandler(settings.LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(file_formatter)
        self._logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs):
        """DEBUG级别日志"""
        self._log(logging.DEBUG, message, kwargs)
    
    def info(self, message: str, **kwargs):
        """INFO级别日志"""
        self._log(logging.INFO, message, kwargs)
    
    def warning(self, message: str, **kwargs):
        """WARNING级别日志"""
        self._log(logging.WARNING, message, kwargs)
    
    def error(self, message: str, **kwargs):
        """ERROR级别日志"""
        self._log(logging.ERROR, message, kwargs)
    
    def critical(self, message: str, **kwargs):
        """CRITICAL级别日志"""
        self._log(logging.CRITICAL, message, kwargs)
    
    def exception(self, message: str, exc: Exception, **kwargs):
        """记录异常日志"""
        extra = kwargs
        extra["exception_type"] = type(exc).__name__
        extra["exception_message"] = str(exc)
        self._log(logging.ERROR, message, extra, exc_info=True)
    
    def _log(self, level: int, message: str, extra: Dict[str, Any], exc_info: bool = False):
        """内部日志记录方法"""
        if extra:
            record = logging.LogRecord(
                name=self._logger.name,
                level=level,
                pathname="",
                lineno=0,
                msg=message,
                args=(),
                exc_info=exc_info if exc_info else None
            )
            record.extra = extra
            self._logger.handle(record)
        else:
            self._logger.log(level, message, exc_info=exc_info)

# 创建全局日志实例
logger = Logger()

# 兼容旧的logging接口
def setup_logger(name: str = "lqm-framework") -> logging.Logger:
    """设置日志记录器（兼容旧接口）"""
    return logging.getLogger(name)
