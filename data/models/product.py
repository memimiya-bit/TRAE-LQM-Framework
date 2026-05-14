"""产品数据模型"""
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

class ProductBase(BaseModel):
    """产品基础模型"""
    name: str
    category: Optional[str] = None
    price: float = 0.0
    description: Optional[str] = None
    stock: int = 0
    
    @field_validator('name')
    def name_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('产品名称不能为空')
        return v
    
    @field_validator('price')
    def price_must_be_non_negative(cls, v):
        if v < 0:
            raise ValueError('价格不能为负数')
        return v
    
    @field_validator('stock')
    def stock_must_be_non_negative(cls, v):
        if v < 0:
            raise ValueError('库存不能为负数')
        return v

class ProductCreate(ProductBase):
    """创建产品模型"""
    pass

class ProductUpdate(BaseModel):
    """更新产品模型"""
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    stock: Optional[int] = None
    status: Optional[str] = None

class ProductResponse(ProductBase):
    """产品响应模型"""
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
