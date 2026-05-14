"""订单服务单元测试"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

class TestOrderService:
    """订单服务测试类"""

    @pytest.fixture
    def order_service(self):
        """获取订单服务实例"""
        from services.order_service import OrderService
        return OrderService()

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

    def test_get_order_by_id_success(self, order_service, mock_db):
        """测试根据ID获取订单成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "user_id": 1,
            "amount": 199.99,
            "status": "pending",
            "created_at": datetime.now()
        }
        with patch("services.order_service.db", mock_db):
            result = order_service.get_order_by_id(1)
            assert result is not None
            assert result["id"] == 1
            assert result["amount"] == 199.99

    def test_get_order_by_id_not_found(self, order_service, mock_db):
        """测试根据ID获取订单不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.order_service.db", mock_db):
            result = order_service.get_order_by_id(999)
            assert result is None

    def test_get_orders_by_user(self, order_service, mock_db):
        """测试获取用户订单列表"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "user_id": 1, "amount": 99.99},
            {"id": 2, "user_id": 1, "amount": 199.99}
        ]
        with patch("services.order_service.db", mock_db):
            result = order_service.get_orders_by_user(1)
            assert len(result) == 2
            assert all(o["user_id"] == 1 for o in result)

    def test_get_orders_by_user_pagination(self, order_service, mock_db):
        """测试获取用户订单列表（分页）"""
        mock_db.fetch_all.return_value = [{"id": 1, "user_id": 1, "amount": 99.99}]
        with patch("services.order_service.db", mock_db):
            result = order_service.get_orders_by_user(1, page=1, page_size=10)
            assert len(result) == 1

    def test_get_all_orders_with_pagination(self, order_service, mock_db):
        """测试获取所有订单（分页）"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "user_id": 1, "amount": 99.99},
            {"id": 2, "user_id": 2, "amount": 199.99}
        ]
        with patch("services.order_service.db", mock_db):
            result = order_service.get_all_orders(page=1, page_size=10)
            assert len(result) == 2

    def test_get_total_orders(self, order_service, mock_db):
        """测试获取订单总数"""
        mock_db.fetch_one.return_value = {"count": 100}
        with patch("services.order_service.db", mock_db):
            result = order_service.get_total_orders()
            assert result == 100

    def test_get_total_orders_by_user(self, order_service, mock_db):
        """测试获取用户订单总数"""
        mock_db.fetch_one.return_value = {"count": 10}
        with patch("services.order_service.db", mock_db):
            result = order_service.get_total_orders_by_user(1)
            assert result == 10

    def test_create_order_success(self, order_service, mock_db):
        """测试创建订单成功"""
        from data.models.order import OrderCreate

        mock_db.insert.return_value = 1

        with patch("services.order_service.db", mock_db):
            order_data = OrderCreate(user_id=1, amount=299.99)
            result = order_service.create_order(order_data)
            assert result == 1
            mock_db.insert.assert_called_once()

    def test_create_order_default_status(self, order_service, mock_db):
        """测试创建订单默认状态为pending"""
        from data.models.order import OrderCreate

        mock_db.insert.return_value = 1

        with patch("services.order_service.db", mock_db):
            order_data = OrderCreate(user_id=1, amount=99.99)
            result = order_service.create_order(order_data)
            assert result == 1
            call_args = mock_db.insert.call_args
            assert call_args[0][1]["status"] == "pending"

    def test_update_order_success(self, order_service, mock_db):
        """测试更新订单成功"""
        from data.models.order import OrderUpdate

        mock_db.update.return_value = 1

        with patch("services.order_service.db", mock_db):
            order_data = OrderUpdate(amount=399.99, status="paid")
            result = order_service.update_order(1, order_data)
            assert result is True

    def test_update_order_partial(self, order_service, mock_db):
        """测试部分更新订单"""
        from data.models.order import OrderUpdate

        mock_db.update.return_value = 1

        with patch("services.order_service.db", mock_db):
            order_data = OrderUpdate(status="shipped")
            result = order_service.update_order(1, order_data)
            assert result is True

    def test_update_order_no_changes(self, order_service, mock_db):
        """测试无更新内容"""
        from data.models.order import OrderUpdate

        with patch("services.order_service.db", mock_db):
            order_data = OrderUpdate()
            result = order_service.update_order(1, order_data)
            assert result is False

    def test_update_order_status(self, order_service, mock_db):
        """测试更新订单状态"""
        mock_db.update.return_value = 1
        with patch("services.order_service.db", mock_db):
            result = order_service.update_order_status(1, "completed")
            assert result is True
            mock_db.update.assert_called_once()

    def test_update_order_status_values(self, order_service, mock_db):
        """测试各种订单状态更新"""
        statuses = ["pending", "paid", "shipped", "completed", "cancelled"]
        mock_db.update.return_value = 1
        with patch("services.order_service.db", mock_db):
            for status in statuses:
                result = order_service.update_order_status(1, status)
                assert result is True

    def test_delete_order_success(self, order_service, mock_db):
        """测试删除订单成功"""
        mock_db.delete.return_value = 1
        with patch("services.order_service.db", mock_db):
            result = order_service.delete_order(1)
            assert result is True
            mock_db.delete.assert_called_once_with("orders", "id = ?", [1])

    def test_delete_order_not_found(self, order_service, mock_db):
        """测试删除订单不存在"""
        mock_db.delete.return_value = 0
        with patch("services.order_service.db", mock_db):
            result = order_service.delete_order(999)
            assert result is False
