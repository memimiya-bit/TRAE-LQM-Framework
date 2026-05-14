"""API v1 路由模块"""
from fastapi import APIRouter
from api.v1.users import router as users_router
from api.v1.orders import router as orders_router
from api.v1.products import router as products_router
from api.v1.tasks import router as tasks_router
from api.v1.mesh import router as mesh_router
from api.v1.security import router as security_router
from api.v1.lifecycle import router as lifecycle_router

router = APIRouter(prefix="/v1")

router.include_router(users_router)
router.include_router(orders_router)
router.include_router(products_router)
router.include_router(tasks_router)
router.include_router(mesh_router)
router.include_router(security_router)
router.include_router(lifecycle_router)
