"""配置加载模块"""
import os
import sys
from dotenv import load_dotenv
from typing import Optional, List

load_dotenv()

class Settings:
    """应用配置类"""

    APP_NAME: str = os.getenv("APP_NAME", "LQM-Microservice-Framework")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    APP_ENV: str = os.getenv("APP_ENV", "development")

    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite")
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "lqm_db")

    _jwt_secret = os.getenv("JWT_SECRET_KEY")
    if not _jwt_secret:
        if os.getenv("APP_ENV", "").lower() == "production":
            print("=" * 60)
            print("❌ 错误: 生产环境必须设置 JWT_SECRET_KEY 环境变量!")
            print("=" * 60)
            sys.exit(1)
        else:
            print("⚠️ 警告: JWT_SECRET_KEY 未设置，使用临时密钥 (仅用于开发)")
            _jwt_secret = "dev-temporary-secret-do-not-use-in-production"
    JWT_SECRET_KEY: str = _jwt_secret

    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "app.log")

    ALLOWED_ORIGINS: List[str] = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080").split(",")

    RATE_LIMIT_MAX_REQUESTS: int = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "100"))
    RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

    # 自适应服务网格配置
    MESH_ENABLED: bool = os.getenv("MESH_ENABLED", "true").lower() == "true"
    MESH_CIRCUIT_BREAKER_THRESHOLD: int = int(os.getenv("MESH_CIRCUIT_BREAKER_THRESHOLD", "50"))
    MESH_CIRCUIT_BREAKER_TIMEOUT: int = int(os.getenv("MESH_CIRCUIT_BREAKER_TIMEOUT", "30"))
    MESH_LATENCY_THRESHOLD_MS: int = int(os.getenv("MESH_LATENCY_THRESHOLD_MS", "1000"))
    MESH_ERROR_RATE_THRESHOLD: float = float(os.getenv("MESH_ERROR_RATE_THRESHOLD", "0.05"))
    MESH_MAX_RETRY_ATTEMPTS: int = int(os.getenv("MESH_MAX_RETRY_ATTEMPTS", "3"))

    # 服务生命周期自治引擎配置
    LIFECYCLE_ENABLED: bool = os.getenv("LIFECYCLE_ENABLED", "true").lower() == "true"
    LIFECYCLE_ASSESSMENT_INTERVAL_HOURS: int = int(os.getenv("LIFECYCLE_ASSESSMENT_INTERVAL_HOURS", "24"))
    LIFECYCLE_HEALTH_THRESHOLD: float = float(os.getenv("LIFECYCLE_HEALTH_THRESHOLD", "0.6"))
    LIFECYCLE_RETIREMENT_THRESHOLD: float = float(os.getenv("LIFECYCLE_RETIREMENT_THRESHOLD", "0.2"))
    LIFECYCLE_OPTIMIZATION_ENABLED: bool = os.getenv("LIFECYCLE_OPTIMIZATION_ENABLED", "true").lower() == "true"

    PUBLIC_PATHS: set = {
        "/health",
        "/metrics",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/favicon.ico"
    }

    @property
    def database_url(self) -> str:
        if self.DB_TYPE == "sqlite":
            return f"sqlite:///./data/{self.DB_NAME}.sqlite"
        elif self.DB_TYPE == "mysql":
            return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        else:
            return f"sqlite:///./data/{self.DB_NAME}.sqlite"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() == "development"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

settings = Settings()
