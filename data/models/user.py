"""用户数据模型"""
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    """用户基础模型"""
    username: str
    email: EmailStr
    
    @field_validator('username')
    def username_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('用户名不能为空')
        if len(v) < 3:
            raise ValueError('用户名至少需要3个字符')
        return v

class UserCreate(UserBase):
    """创建用户模型"""
    password: str
    
    @field_validator('password')
    def password_must_be_strong(cls, v):
        if len(v) < 6:
            raise ValueError('密码至少需要6个字符')
        return v

class UserUpdate(BaseModel):
    """更新用户模型"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserInDB(UserBase):
    """数据库用户模型"""
    id: int
    role: str = 'user'
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserResponse(UserBase):
    """用户响应模型"""
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """Token响应模型"""
    access_token: str
    token_type: str = 'bearer'

class TokenData(BaseModel):
    """Token数据模型"""
    username: Optional[str] = None
