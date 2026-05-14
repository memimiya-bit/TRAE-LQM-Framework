"""订单服务模块"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from data.database import db
from data.models.order import OrderCreate, OrderUpdate
from utils.logger import logger

class OrderService:
    """订单服务类"""
    
    def get_order_by_id(self, order_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取订单"""
        return db.fetch_one("SELECT * FROM orders WHERE id = ?", [order_id])
    
    def get_orders_by_user(self, user_id: int, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取用户订单列表"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [user_id, page_size, offset]
        )
    
    def get_all_orders(self, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取所有订单（分页）"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [page_size, offset]
        )
    
    def get_total_orders(self) -> int:
        """获取订单总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM orders")
        return result["count"] if result else 0
    
    def get_total_orders_by_user(self, user_id: int) -> int:
        """获取用户订单总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM orders WHERE user_id = ?", [user_id])
        return result["count"] if result else 0
    
    def create_order(self, order_data: OrderCreate) -> int:
        """创建订单"""
        data = {
            "user_id": order_data.user_id,
            "amount": order_data.amount,
            "status": "pending"
        }
        order_id = db.insert("orders", data)
        logger.info(f"订单创建成功: {order_id}")
        return order_id
    
    def update_order(self, order_id: int, order_data: OrderUpdate) -> bool:
        """更新订单"""
        data = {}
        if order_data.status:
            data["status"] = order_data.status
        if order_data.amount:
            data["amount"] = order_data.amount
        
        if data:
            data["updated_at"] = datetime.now()
            rowcount = db.update("orders", data, "id = ?", [order_id])
            return rowcount > 0
        return False
    
    def update_order_status(self, order_id: int, status: str) -> bool:
        """更新订单状态"""
        data = {
            "status": status,
            "updated_at": datetime.now()
        }
        rowcount = db.update("orders", data, "id = ?", [order_id])
        if rowcount > 0:
            logger.info(f"订单状态更新: {order_id} -> {status}")
        return rowcount > 0
    
    def delete_order(self, order_id: int) -> bool:
        """删除订单"""
        rowcount = db.delete("orders", "id = ?", [order_id])
        if rowcount > 0:
            logger.info(f"订单删除成功: {order_id}")
        return rowcount > 0

# 创建全局订单服务实例
order_service = OrderService()
