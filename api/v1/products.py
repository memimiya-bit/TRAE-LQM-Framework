"""产品API路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from services.product_service import product_service
from data.models.product import ProductCreate, ProductUpdate, ProductResponse
from api.middleware.auth import get_current_user, get_current_admin
from utils.response import ResponseModel, PaginatedResponse

router = APIRouter(prefix="/products", tags=["产品管理"])

@router.get("/", response_model=PaginatedResponse[ProductResponse])
async def get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str = Query(None)
):
    """获取产品列表（公开）"""
    if category:
        products = product_service.get_products_by_category(category, page, page_size)
        total = product_service.get_total_products_by_category(category)
    else:
        products = product_service.get_all_products(page, page_size)
        total = product_service.get_total_products()
    return PaginatedResponse.success(products, total, page, page_size)

@router.get("/categories", response_model=ResponseModel[list])
async def get_categories():
    """获取所有产品分类（公开）"""
    categories = product_service.get_categories()
    return ResponseModel.success(data=categories)

@router.get("/{product_id}", response_model=ResponseModel[ProductResponse])
async def get_product(product_id: int):
    """获取产品详情（公开）"""
    product = product_service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")
    return ResponseModel.success(data=product)

@router.post("/", response_model=ResponseModel[ProductResponse])
async def create_product(product_data: ProductCreate, current_user: dict = Depends(get_current_admin)):
    """创建产品（管理员）"""
    product_id = product_service.create_product(product_data)
    product = product_service.get_product_by_id(product_id)
    return ResponseModel.success(data=product, message="产品创建成功")

@router.put("/{product_id}", response_model=ResponseModel[ProductResponse])
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """更新产品（管理员）"""
    success = product_service.update_product(product_id, product_data)
    if not success:
        raise HTTPException(status_code=404, detail="产品不存在")
    
    product = product_service.get_product_by_id(product_id)
    return ResponseModel.success(data=product, message="更新成功")

@router.delete("/{product_id}", response_model=ResponseModel[dict])
async def delete_product(product_id: int, current_user: dict = Depends(get_current_admin)):
    """删除产品（管理员）"""
    success = product_service.delete_product(product_id)
    if not success:
        raise HTTPException(status_code=404, detail="产品不存在")
    return ResponseModel.success(data={"id": product_id}, message="删除成功")
