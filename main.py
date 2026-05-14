"""LQM轻量级微服务框架 - 主入口文件"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from api import router as api_router
from api.middleware.security import SecurityMiddleware
from utils.exceptions import (
    LQMException, lqm_exception_handler, 
    http_exception_handler, general_exception_handler
)
from config.settings import settings
from utils.logger import logger

# 创建FastAPI应用
app = FastAPI(
    title="LQM轻量级微服务框架",
    description="基于TRAE MCP机制的轻量级微服务框架",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加安全中间件
app.add_middleware(SecurityMiddleware)

# 添加异常处理器
app.add_exception_handler(LQMException, lqm_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# 注册API路由
app.include_router(api_router)

@app.on_event("startup")
async def startup_event():
    """启动事件：初始化服务"""
    logger.info("LQM服务启动成功")

@app.on_event("shutdown")
async def shutdown_event():
    """关闭事件：清理资源"""
    logger.info("LQM服务已关闭")

@app.get("/")
async def root():
    """健康检查接口"""
    return {
        "message": "LQM轻量级微服务框架运行中",
        "version": "1.0.0",
        "status": "healthy"
    }

@app.get("/health")
async def health_check():
    """健康检查详细信息"""
    return {
        "status": "healthy",
        "service": "LQM-Microservice-Framework",
        "version": "1.0.0"
    }

@app.get("/metrics")
async def get_metrics():
    """获取服务指标"""
    return {
        "status": "healthy",
        "uptime": "N/A",
        "requests": {
            "total": 0,
            "success": 0,
            "failed": 0
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
