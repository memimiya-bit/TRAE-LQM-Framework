"""ETL日志工具"""
import logging
import sys
from datetime import datetime

class ETLLogger:
    """ETL日志记录器"""
    
    def __init__(self, name: str = "ETL", log_file: str = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # 避免重复添加处理器
        if not self.logger.handlers:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            # 控制台处理器
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
            
            # 文件处理器
            if log_file:
                file_handler = logging.FileHandler(log_file, encoding='utf-8')
                file_handler.setFormatter(formatter)
                self.logger.addHandler(file_handler)
    
    def info(self, message: str):
        """记录信息日志"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """记录警告日志"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """记录错误日志"""
        self.logger.error(message)
    
    def debug(self, message: str):
        """记录调试日志"""
        self.logger.debug(message)
    
    def log_pipeline_start(self, pipeline_name: str):
        """记录管道开始"""
        self.info(f"========== ETL Pipeline [{pipeline_name}] Started ==========")
    
    def log_pipeline_end(self, pipeline_name: str, records_processed: int, duration: float):
        """记录管道结束"""
        self.info(f"========== ETL Pipeline [{pipeline_name}] Completed ==========")
        self.info(f"Records processed: {records_processed}")
        self.info(f"Duration: {duration:.2f} seconds")
    
    def log_extract_start(self, extractor_name: str):
        """记录提取开始"""
        self.info(f"Extracting data with {extractor_name}...")
    
    def log_extract_end(self, record_count: int):
        """记录提取结束"""
        self.info(f"Extracted {record_count} records")
    
    def log_transform_start(self, transformer_name: str):
        """记录转换开始"""
        self.info(f"Transforming data with {transformer_name}...")
    
    def log_transform_end(self, record_count: int):
        """记录转换结束"""
        self.info(f"Transformed {record_count} records")
    
    def log_load_start(self, loader_name: str):
        """记录加载开始"""
        self.info(f"Loading data with {loader_name}...")
    
    def log_load_end(self, record_count: int):
        """记录加载结束"""
        self.info(f"Loaded {record_count} records")
    
    def log_error(self, stage: str, error: Exception):
        """记录错误"""
        self.error(f"Error in {stage}: {str(error)}")

# 创建全局日志实例
etl_logger = ETLLogger("LQM-ETL")
