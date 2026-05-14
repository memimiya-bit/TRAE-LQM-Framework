"""统一响应格式模块"""
from typing import Optional, Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")

class ResponseModel(BaseModel, Generic[T]):
    """统一响应模型"""
    code: int = 0
    message: str = "success"
    data: Optional[T] = None
    
    @classmethod
    def success(cls, data: Optional[T] = None, message: str = "success") -> "ResponseModel[T]":
        """成功响应"""
        return cls(code=0, message=message, data=data)
    
    @classmethod
    def error(cls, code: int = -1, message: str = "error", data: Optional[T] = None) -> "ResponseModel[T]":
        """错误响应"""
        return cls(code=code, message=message, data=data)
    
    @classmethod
    def not_found(cls, message: str = "资源不存在") -> "ResponseModel[T]":
        """资源不存在响应"""
        return cls(code=404, message=message)
    
    @classmethod
    def unauthorized(cls, message: str = "未授权") -> "ResponseModel[T]":
        """未授权响应"""
        return cls(code=401, message=message)
    
    @classmethod
    def forbidden(cls, message: str = "禁止访问") -> "ResponseModel[T]":
        """禁止访问响应"""
        return cls(code=403, message=message)
    
    @classmethod
    def validation_error(cls, message: str = "参数验证失败") -> "ResponseModel[T]":
        """验证错误响应"""
        return cls(code=400, message=message)

class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    code: int = 0
    message: str = "success"
    data: Optional[list[T]] = None
    total: int = 0
    page: int = 1
    page_size: int = 20
    total_pages: int = 0
    
    @classmethod
    def success(cls, data: list[T], total: int, page: int, page_size: int) -> "PaginatedResponse[T]":
        """创建分页响应"""
        total_pages = (total + page_size - 1) // page_size
        return cls(
            code=0,
            message="success",
            data=data,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
