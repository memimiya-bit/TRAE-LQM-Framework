"""产品服务单元测试"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

class TestProductService:
    """产品服务测试类"""

    @pytest.fixture
    def product_service(self):
        """获取产品服务实例"""
        from services.product_service import ProductService
        return ProductService()

    @pytest.fixture
    def mock_db(self):
        """模拟数据库"""
        mock = MagicMock()
        mock.fetch_one.return_value = None
        mock.fetch_all.return_value = []
        mock.insert.return_value = 1
        mock.update.return_value = 1
        mock.delete.return_value = 1
        return mock

    def test_get_product_by_id_success(self, product_service, mock_db):
        """测试根据ID获取产品成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "name": "测试产品",
            "category": "电子产品",
            "price": 99.99,
            "stock": 100,
            "status": "available"
        }
        with patch("services.product_service.db", mock_db):
            result = product_service.get_product_by_id(1)
            assert result is not None
            assert result["id"] == 1
            assert result["name"] == "测试产品"

    def test_get_product_by_id_not_found(self, product_service, mock_db):
        """测试根据ID获取产品不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.product_service.db", mock_db):
            result = product_service.get_product_by_id(999)
            assert result is None

    def test_get_product_by_name_success(self, product_service, mock_db):
        """测试根据名称获取产品成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "name": "iPhone",
            "category": "手机"
        }
        with patch("services.product_service.db", mock_db):
            result = product_service.get_product_by_name("iPhone")
            assert result is not None
            assert result["name"] == "iPhone"

    def test_get_all_products_with_pagination(self, product_service, mock_db):
        """测试获取产品列表（分页）"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "name": "产品1", "price": 99.99},
            {"id": 2, "name": "产品2", "price": 199.99}
        ]
        with patch("services.product_service.db", mock_db):
            result = product_service.get_all_products(page=1, page_size=10)
            assert len(result) == 2
            mock_db.fetch_all.assert_called_once()

    def test_get_products_by_category(self, product_service, mock_db):
        """测试按分类获取产品"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "name": "iPhone", "category": "手机"},
            {"id": 2, "name": "Galaxy", "category": "手机"}
        ]
        with patch("services.product_service.db", mock_db):
            result = product_service.get_products_by_category("手机")
            assert len(result) == 2
            assert all(p["category"] == "手机" for p in result)

    def test_get_total_products(self, product_service, mock_db):
        """测试获取产品总数"""
        mock_db.fetch_one.return_value = {"count": 50}
        with patch("services.product_service.db", mock_db):
            result = product_service.get_total_products()
            assert result == 50

    def test_get_categories(self, product_service, mock_db):
        """测试获取所有分类"""
        mock_db.fetch_all.return_value = [
            {"category": "手机"},
            {"category": "电脑"},
            {"category": "平板"}
        ]
        with patch("services.product_service.db", mock_db):
            result = product_service.get_categories()
            assert len(result) == 3
            assert "手机" in result
            assert "电脑" in result

    def test_create_product_success(self, product_service, mock_db):
        """测试创建产品成功"""
        from data.models.product import ProductCreate

        mock_db.insert.return_value = 1

        with patch("services.product_service.db", mock_db):
            product_data = ProductCreate(
                name="新手机",
                category="手机",
                price=2999.99,
                description="全新智能手机",
                stock=100
            )
            result = product_service.create_product(product_data)
            assert result == 1
            mock_db.insert.assert_called_once()

    def test_update_product_success(self, product_service, mock_db):
        """测试更新产品成功"""
        from data.models.product import ProductUpdate

        mock_db.update.return_value = 1

        with patch("services.product_service.db", mock_db):
            product_data = ProductUpdate(price=1999.99, stock=50)
            result = product_service.update_product(1, product_data)
            assert result is True

    def test_update_product_partial(self, product_service, mock_db):
        """测试部分更新产品"""
        from data.models.product import ProductUpdate

        mock_db.update.return_value = 1

        with patch("services.product_service.db", mock_db):
            product_data = ProductUpdate(price=1599.99)
            result = product_service.update_product(1, product_data)
            assert result is True

    def test_update_product_no_changes(self, product_service, mock_db):
        """测试无更新内容"""
        from data.models.product import ProductUpdate

        with patch("services.product_service.db", mock_db):
            product_data = ProductUpdate()
            result = product_service.update_product(1, product_data)
            assert result is False

    def test_delete_product_success(self, product_service, mock_db):
        """测试删除产品成功"""
        mock_db.delete.return_value = 1
        with patch("services.product_service.db", mock_db):
            result = product_service.delete_product(1)
            assert result is True
            mock_db.delete.assert_called_once_with("products", "id = ?", [1])

    def test_delete_product_not_found(self, product_service, mock_db):
        """测试删除产品不存在"""
        mock_db.delete.return_value = 0
        with patch("services.product_service.db", mock_db):
            result = product_service.delete_product(999)
            assert result is False

    def test_update_product_status(self, product_service, mock_db):
        """测试更新产品状态"""
        mock_db.update.return_value = 1
        with patch("services.product_service.db", mock_db):
            result = product_service.update_product_status(1, "discontinued")
            assert result is True
