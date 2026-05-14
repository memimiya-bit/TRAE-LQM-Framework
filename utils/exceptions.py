"""统一错误处理模块"""
from typing import Dict, Any, Optional
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.status import HTTP_500_INTERNAL_SERVER_ERROR

class LQMException(Exception):
    """LQM框架基础异常类"""
    
    def __init__(self, message: str, code: int = 500, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}

class ValidationError(LQMException):
    """数据验证异常"""
    def __init__(self, message: str, field: Optional[str] = None):
        details = {"field": field} if field else {}
        super().__init__(message, code=400, details=details)

class AuthenticationError(LQMException):
    """认证异常"""
    def __init__(self, message: str = "认证失败"):
        super().__init__(message, code=401)

class AuthorizationError(LQMException):
    """授权异常"""
    def __init__(self, message: str = "权限不足"):
        super().__init__(message, code=403)

class ResourceNotFoundError(LQMException):
    """资源不存在异常"""
    def __init__(self, message: str = "资源不存在"):
        super().__init__(message, code=404)

class ConflictError(LQMException):
    """冲突异常"""
    def __init__(self, message: str = "资源冲突"):
        super().__init__(message, code=409)

class RateLimitError(LQMException):
    """限流异常"""
    def __init__(self, message: str = "请求过于频繁"):
        super().__init__(message, code=429)

class DatabaseError(LQMException):
    """数据库异常"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code=500, details=details)

def build_error_response(
    exc: Exception,
    request: Optional[Request] = None
) -> JSONResponse:
    """构建统一错误响应"""
    error_info = {
        "error": {
            "code": getattr(exc, 'code', HTTP_500_INTERNAL_SERVER_ERROR),
            "message": str(exc),
            "details": getattr(exc, 'details', {}),
            "path": str(request.url) if request else "",
            "timestamp": None
        }
    }
    return JSONResponse(
        status_code=error_info["error"]["code"],
        content=error_info
    )

async def lqm_exception_handler(request: Request, exc: LQMException) -> JSONResponse:
    """LQM自定义异常处理器"""
    return build_error_response(exc, request)

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """FastAPI HTTP异常处理器"""
    error_info = {
        "error": {
            "code": exc.status_code,
            "message": exc.detail,
            "details": {},
            "path": str(request.url),
            "timestamp": None
        }
    }
    return JSONResponse(status_code=exc.status_code, content=error_info)

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """通用异常处理器"""
    error_info = {
        "error": {
            "code": HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "服务器内部错误",
            "details": {"original": str(exc)},
            "path": str(request.url),
            "timestamp": None
        }
    }
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_info
    )
