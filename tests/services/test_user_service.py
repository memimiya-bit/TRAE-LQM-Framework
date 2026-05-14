"""用户服务单元测试"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta

class TestUserService:
    """用户服务测试类"""

    @pytest.fixture
    def user_service(self):
        """获取用户服务实例"""
        from services.user_service import UserService
        return UserService()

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

    def test_get_user_by_id_success(self, user_service, mock_db):
        """测试根据ID获取用户成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "username": "test_user",
            "email": "test@example.com",
            "created_at": datetime.now()
        }
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_id(1)
            assert result is not None
            assert result["id"] == 1
            assert result["username"] == "test_user"
            mock_db.fetch_one.assert_called_once_with("SELECT * FROM users WHERE id = ?", [1])

    def test_get_user_by_id_not_found(self, user_service, mock_db):
        """测试根据ID获取用户不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_id(999)
            assert result is None

    def test_get_user_by_username_success(self, user_service, mock_db):
        """测试根据用户名获取用户成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "username": "test_user",
            "email": "test@example.com"
        }
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_username("test_user")
            assert result is not None
            assert result["username"] == "test_user"

    def test_get_user_by_username_not_found(self, user_service, mock_db):
        """测试根据用户名获取用户不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_username("nonexistent")
            assert result is None

    def test_get_user_by_email_success(self, user_service, mock_db):
        """测试根据邮箱获取用户成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "username": "test_user",
            "email": "test@example.com"
        }
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_email("test@example.com")
            assert result is not None
            assert result["email"] == "test@example.com"

    def test_get_user_by_email_not_found(self, user_service, mock_db):
        """测试根据邮箱获取用户不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.user_service.db", mock_db):
            result = user_service.get_user_by_email("nonexistent@example.com")
            assert result is None

    def test_get_all_users_with_pagination(self, user_service, mock_db):
        """测试获取用户列表（分页）"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "username": "user1", "email": "user1@example.com"},
            {"id": 2, "username": "user2", "email": "user2@example.com"}
        ]
        with patch("services.user_service.db", mock_db):
            result = user_service.get_all_users(page=1, page_size=10)
            assert len(result) == 2
            mock_db.fetch_all.assert_called_once()

    def test_get_total_users(self, user_service, mock_db):
        """测试获取用户总数"""
        mock_db.fetch_one.return_value = {"count": 100}
        with patch("services.user_service.db", mock_db):
            result = user_service.get_total_users()
            assert result == 100

    def test_get_total_users_no_users(self, user_service, mock_db):
        """测试无用户时总数为0"""
        mock_db.fetch_one.return_value = None
        with patch("services.user_service.db", mock_db):
            result = user_service.get_total_users()
            assert result == 0

    def test_create_user_success(self, user_service, mock_db):
        """测试创建用户成功"""
        from data.models.user import UserCreate

        mock_db.fetch_one.return_value = None
        mock_db.insert.return_value = 1

        with patch("services.user_service.db", mock_db):
            user_data = UserCreate(
                username="new_user",
                email="new@example.com",
                password="SecurePass123"
            )
            result = user_service.create_user(user_data)
            assert result == 1
            mock_db.insert.assert_called_once()

    def test_create_user_duplicate_username(self, user_service, mock_db):
        """测试创建用户 - 用户名已存在"""
        from data.models.user import UserCreate

        mock_db.fetch_one.side_effect = [
            {"id": 1, "username": "existing_user"},
            None
        ]

        with patch("services.user_service.db", mock_db):
            user_data = UserCreate(
                username="existing_user",
                email="new@example.com",
                password="SecurePass123"
            )
            with pytest.raises(ValueError, match="用户名已存在"):
                user_service.create_user(user_data)

    def test_create_user_duplicate_email(self, user_service, mock_db):
        """测试创建用户 - 邮箱已存在"""
        from data.models.user import UserCreate

        mock_db.fetch_one.side_effect = [
            None,
            {"id": 1, "email": "existing@example.com"}
        ]

        with patch("services.user_service.db", mock_db):
            user_data = UserCreate(
                username="new_user",
                email="existing@example.com",
                password="SecurePass123"
            )
            with pytest.raises(ValueError, match="邮箱已被注册"):
                user_service.create_user(user_data)

    def test_update_user_success(self, user_service, mock_db):
        """测试更新用户成功"""
        from data.models.user import UserUpdate

        mock_db.fetch_one.side_effect = [
            {"id": 1, "username": "old_name"},
            {"id": 1, "username": "old_name"},
            None
        ]
        mock_db.update.return_value = 1

        with patch("services.user_service.db", mock_db):
            user_data = UserUpdate(username="new_name")
            result = user_service.update_user(1, user_data)
            assert result is True

    def test_update_user_username_taken(self, user_service, mock_db):
        """测试更新用户 - 用户名被占用"""
        from data.models.user import UserUpdate

        mock_db.fetch_one.side_effect = [
            {"id": 1, "username": "old_name"},
            {"id": 2, "username": "new_name"}
        ]

        with patch("services.user_service.db", mock_db):
            user_data = UserUpdate(username="new_name")
            with pytest.raises(ValueError, match="用户名已被使用"):
                user_service.update_user(1, user_data)

    def test_delete_user_success(self, user_service, mock_db):
        """测试删除用户成功"""
        mock_db.delete.return_value = 1
        with patch("services.user_service.db", mock_db):
            result = user_service.delete_user(1)
            assert result is True
            mock_db.delete.assert_called_once_with("users", "id = ?", [1])

    def test_delete_user_not_found(self, user_service, mock_db):
        """测试删除用户不存在"""
        mock_db.delete.return_value = 0
        with patch("services.user_service.db", mock_db):
            result = user_service.delete_user(999)
            assert result is False

    def test_verify_password(self):
        """测试密码验证"""
        from services.user_service import verify_password, get_password_hash

        password = "SecurePass123"
        hashed = get_password_hash(password)

        assert verify_password(password, hashed) is True
        assert verify_password("wrong_password", hashed) is False

    def test_get_password_hash(self):
        """测试密码哈希生成"""
        from services.user_service import get_password_hash

        password = "SecurePass123"
        hashed = get_password_hash(password)

        assert hashed != password
        assert len(hashed) > 20

    def test_create_access_token(self):
        """测试创建访问令牌"""
        from services.user_service import create_access_token

        data = {"sub": "test_user", "user_id": 1}
        token = create_access_token(data, expires_delta=timedelta(minutes=30))

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 20

    def test_create_access_token_without_expiry(self):
        """测试创建访问令牌（无过期时间）"""
        from services.user_service import create_access_token

        data = {"sub": "test_user", "user_id": 1}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)
