"""任务数据模型"""
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    """任务基础模型"""
    title: str
    description: Optional[str] = None
    priority: str = 'medium'
    assignee_id: Optional[int] = None
    due_date: Optional[datetime] = None
    
    @field_validator('title')
    def title_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('任务标题不能为空')
        return v
    
    @field_validator('priority')
    def priority_must_be_valid(cls, v):
        valid_priorities = ['low', 'medium', 'high', 'urgent']
        if v not in valid_priorities:
            raise ValueError(f'优先级必须是 {valid_priorities} 之一')
        return v

class TaskCreate(TaskBase):
    """创建任务模型"""
    pass

class TaskUpdate(BaseModel):
    """更新任务模型"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[int] = None
    due_date: Optional[datetime] = None

class TaskResponse(TaskBase):
    """任务响应模型"""
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
