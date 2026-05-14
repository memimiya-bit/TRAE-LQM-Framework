"""pytest配置文件 - 共享fixtures"""
import os
import sys
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("DB_TYPE", "sqlite")
os.environ.setdefault("DB_NAME", "test_lqm")

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """设置测试环境"""
    from config.settings import Settings
    settings = Settings()
    yield settings

@pytest.fixture
def mock_db():
    """模拟数据库"""
    mock = MagicMock()
    mock.fetch_one.return_value = None
    mock.fetch_all.return_value = []
    mock.insert.return_value = 1
    mock.update.return_value = 1
    mock.delete.return_value = 1
    return mock

@pytest.fixture
def sample_user_data():
    """示例用户数据"""
    return {
        "username": "test_user",
        "email": "test@example.com",
        "password": "SecurePass123"
    }

@pytest.fixture
def sample_product_data():
    """示例产品数据"""
    return {
        "name": "测试产品",
        "category": "电子产品",
        "price": 99.99,
        "description": "这是一个测试产品",
        "stock": 100
    }

@pytest.fixture
def sample_order_data():
    """示例订单数据"""
    return {
        "user_id": 1,
        "amount": 199.99,
        "status": "pending"
    }

@pytest.fixture
def sample_task_data():
    """示例任务数据"""
    return {
        "title": "测试任务",
        "description": "这是一个测试任务",
        "priority": "high",
        "assignee_id": 1,
        "due_date": "2026-12-31"
    }
