import os
from pydantic_settings import BaseSettings
from loguru import logger

class Settings(BaseSettings):
    # 服务配置
    rag_host: str = "0.0.0.0"
    rag_port: int = 8000
    workers: int = 2
    
    # 向量数据库配置
    chroma_persist_directory: str = "./chroma_db"
    
    # 模型配置
    embedding_model: str = "all-MiniLM-L6-v2"  # 轻量级模型，适合4G内存
    embedding_dimension: int = 384
    
    # 文本处理配置
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # 检索配置
    top_k: int = 3
    similarity_threshold: float = 0.7
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "./logs/rag_system.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 初始化配置
settings = Settings()

# 配置日志
logger.remove()
logger.add(
    settings.log_file,
    level=settings.log_level,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    rotation="10 MB",
    retention="30 days"
)
logger.add(
    lambda msg: print(msg, end=""),
    level=settings.log_level
)