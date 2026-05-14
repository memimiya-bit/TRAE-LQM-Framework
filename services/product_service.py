"""产品服务模块"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from data.database import db
from data.models.product import ProductCreate, ProductUpdate
from utils.logger import logger

class ProductService:
    """产品服务类"""
    
    def get_product_by_id(self, product_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取产品"""
        return db.fetch_one("SELECT * FROM products WHERE id = ?", [product_id])
    
    def get_product_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """根据名称获取产品"""
        return db.fetch_one("SELECT * FROM products WHERE name = ?", [name])
    
    def get_all_products(self, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取产品列表（分页）"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM products ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [page_size, offset]
        )
    
    def get_products_by_category(self, category: str, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """按分类获取产品"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM products WHERE category = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [category, page_size, offset]
        )
    
    def get_total_products(self) -> int:
        """获取产品总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM products")
        return result["count"] if result else 0
    
    def get_total_products_by_category(self, category: str) -> int:
        """获取分类产品总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM products WHERE category = ?", [category])
        return result["count"] if result else 0
    
    def get_categories(self) -> List[str]:
        """获取所有分类"""
        rows = db.fetch_all("SELECT DISTINCT category FROM products WHERE category IS NOT NULL")
        return [row["category"] for row in rows]
    
    def create_product(self, product_data: ProductCreate) -> int:
        """创建产品"""
        data = {
            "name": product_data.name,
            "category": product_data.category,
            "price": product_data.price,
            "description": product_data.description,
            "stock": product_data.stock,
            "status": "available"
        }
        product_id = db.insert("products", data)
        logger.info(f"产品创建成功: {product_id}")
        return product_id
    
    def update_product(self, product_id: int, product_data: ProductUpdate) -> bool:
        """更新产品"""
        data = {}
        if product_data.name:
            data["name"] = product_data.name
        if product_data.category:
            data["category"] = product_data.category
        if product_data.price:
            data["price"] = product_data.price
        if product_data.description:
            data["description"] = product_data.description
        if product_data.stock:
            data["stock"] = product_data.stock
        if product_data.status:
            data["status"] = product_data.status
        
        if data:
            data["updated_at"] = datetime.now()
            rowcount = db.update("products", data, "id = ?", [product_id])
            return rowcount > 0
        return False
    
    def delete_product(self, product_id: int) -> bool:
        """删除产品"""
        rowcount = db.delete("products", "id = ?", [product_id])
        if rowcount > 0:
            logger.info(f"产品删除成功: {product_id}")
        return rowcount > 0

# 创建全局产品服务实例
product_service = ProductService()
