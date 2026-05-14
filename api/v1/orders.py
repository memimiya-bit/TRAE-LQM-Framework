"""订单API路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from services.order_service import order_service
from services.user_service import user_service
from data.models.order import OrderCreate, OrderUpdate, OrderResponse
from api.middleware.auth import get_current_user, get_current_admin
from utils.response import ResponseModel, PaginatedResponse

router = APIRouter(prefix="/orders", tags=["订单管理"])

@router.post("/", response_model=ResponseModel[OrderResponse])
async def create_order(order_data: OrderCreate, current_user: dict = Depends(get_current_user)):
    """创建订单"""
    # 验证用户存在
    user = user_service.get_user_by_id(order_data.user_id)
    if not user:
        raise HTTPException(status_code=400, detail="用户不存在")
    
    # 用户只能创建自己的订单，管理员可以创建任意订单
    if current_user["id"] != order_data.user_id and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    
    order_id = order_service.create_order(order_data)
    order = order_service.get_order_by_id(order_id)
    return ResponseModel.success(data=order, message="订单创建成功")

@router.get("/", response_model=PaginatedResponse[OrderResponse])
async def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_admin)
):
    """获取所有订单（管理员）"""
    orders = order_service.get_all_orders(page, page_size)
    total = order_service.get_total_orders()
    return PaginatedResponse.success(orders, total, page, page_size)

@router.get("/my", response_model=PaginatedResponse[OrderResponse])
async def get_my_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户订单"""
    orders = order_service.get_orders_by_user(current_user["id"], page, page_size)
    total = order_service.get_total_orders_by_user(current_user["id"])
    return PaginatedResponse.success(orders, total, page, page_size)

@router.get("/{order_id}", response_model=ResponseModel[OrderResponse])
async def get_order(order_id: int, current_user: dict = Depends(get_current_user)):
    """获取订单详情"""
    order = order_service.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    # 只能查看自己的订单或管理员可查看所有
    if order["user_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权访问")
    
    return ResponseModel.success(data=order)

@router.put("/{order_id}", response_model=ResponseModel[OrderResponse])
async def update_order(
    order_id: int,
    order_data: OrderUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新订单"""
    order = order_service.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    # 只能更新自己的订单或管理员可更新所有
    if order["user_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    
    success = order_service.update_order(order_id, order_data)
    if not success:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    order = order_service.get_order_by_id(order_id)
    return ResponseModel.success(data=order, message="更新成功")

@router.patch("/{order_id}/status", response_model=ResponseModel[OrderResponse])
async def update_order_status(
    order_id: int,
    status: str,
    current_user: dict = Depends(get_current_admin)
):
    """更新订单状态（管理员）"""
    valid_status = ["pending", "paid", "shipped", "completed", "cancelled"]
    if status not in valid_status:
        raise HTTPException(status_code=400, detail=f"无效状态，可选: {valid_status}")
    
    success = order_service.update_order_status(order_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    order = order_service.get_order_by_id(order_id)
    return ResponseModel.success(data=order, message="状态更新成功")

@router.delete("/{order_id}", response_model=ResponseModel[dict])
async def delete_order(order_id: int, current_user: dict = Depends(get_current_admin)):
    """删除订单（管理员）"""
    success = order_service.delete_order(order_id)
    if not success:
        raise HTTPException(status_code=404, detail="订单不存在")
    return ResponseModel.success(data={"id": order_id}, message="删除成功")
