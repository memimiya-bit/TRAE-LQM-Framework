"""订单数据模型"""
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

class OrderBase(BaseModel):
    """订单基础模型"""
    user_id: int
    amount: float
    
    @field_validator('amount')
    def amount_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('订单金额必须大于0')
        return v

class OrderCreate(OrderBase):
    """创建订单模型"""
    pass

class OrderUpdate(BaseModel):
    """更新订单模型"""
    status: Optional[str] = None
    amount: Optional[float] = None

class OrderResponse(OrderBase):
    """订单响应模型"""
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
