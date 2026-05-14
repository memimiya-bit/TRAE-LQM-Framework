"""用户API路由"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from typing import Optional
from services.user_service import user_service
from data.models.user import UserCreate, UserUpdate, UserResponse, Token
from api.middleware.auth import get_current_user, get_current_admin
from utils.response import ResponseModel, PaginatedResponse

router = APIRouter(prefix="/users", tags=["用户管理"])

@router.post("/auth/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """用户登录"""
    user = user_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = user_service.generate_token(user)
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/", response_model=ResponseModel[UserResponse])
async def create_user(user_data: UserCreate):
    """创建用户"""
    try:
        user_id = user_service.create_user(user_data)
        user = user_service.get_user_by_id(user_id)
        return ResponseModel.success(data=user, message="用户创建成功")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=PaginatedResponse[UserResponse])
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_admin)
):
    """获取用户列表（管理员）"""
    users = user_service.get_all_users(page, page_size)
    total = user_service.get_total_users()
    return PaginatedResponse.success(users, total, page, page_size)

@router.get("/me", response_model=ResponseModel[UserResponse])
async def read_users_me(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return ResponseModel.success(data=current_user)

@router.get("/{user_id}", response_model=ResponseModel[UserResponse])
async def get_user(user_id: int, current_user: dict = Depends(get_current_user)):
    """获取用户详情"""
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 只能查看自己或管理员可查看所有
    if current_user["id"] != user_id and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权访问")
    
    return ResponseModel.success(data=user)

@router.put("/{user_id}", response_model=ResponseModel[UserResponse])
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新用户"""
    # 只能更新自己或管理员可更新所有
    if current_user["id"] != user_id and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    
    try:
        success = user_service.update_user(user_id, user_data)
        if not success:
            raise HTTPException(status_code=404, detail="用户不存在")
        user = user_service.get_user_by_id(user_id)
        return ResponseModel.success(data=user, message="更新成功")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", response_model=ResponseModel[dict])
async def delete_user(user_id: int, current_user: dict = Depends(get_current_admin)):
    """删除用户（管理员）"""
    success = user_service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    return ResponseModel.success(data={"id": user_id}, message="删除成功")
