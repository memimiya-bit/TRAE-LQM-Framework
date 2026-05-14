"""任务服务单元测试"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

class TestTaskService:
    """任务服务测试类"""

    @pytest.fixture
    def task_service(self):
        """获取任务服务实例"""
        from services.task_service import TaskService
        return TaskService()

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

    def test_get_task_by_id_success(self, task_service, mock_db):
        """测试根据ID获取任务成功"""
        mock_db.fetch_one.return_value = {
            "id": 1,
            "title": "测试任务",
            "description": "这是一个测试任务",
            "status": "todo",
            "priority": "high",
            "assignee_id": 1
        }
        with patch("services.task_service.db", mock_db):
            result = task_service.get_task_by_id(1)
            assert result is not None
            assert result["id"] == 1
            assert result["title"] == "测试任务"

    def test_get_task_by_id_not_found(self, task_service, mock_db):
        """测试根据ID获取任务不存在"""
        mock_db.fetch_one.return_value = None
        with patch("services.task_service.db", mock_db):
            result = task_service.get_task_by_id(999)
            assert result is None

    def test_get_tasks_by_assignee(self, task_service, mock_db):
        """测试获取用户任务列表"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "title": "任务1", "assignee_id": 1},
            {"id": 2, "title": "任务2", "assignee_id": 1}
        ]
        with patch("services.task_service.db", mock_db):
            result = task_service.get_tasks_by_assignee(1)
            assert len(result) == 2
            assert all(t["assignee_id"] == 1 for t in result)

    def test_get_tasks_by_assignee_pagination(self, task_service, mock_db):
        """测试获取用户任务列表（分页）"""
        mock_db.fetch_all.return_value = [{"id": 1, "title": "任务1", "assignee_id": 1}]
        with patch("services.task_service.db", mock_db):
            result = task_service.get_tasks_by_assignee(1, page=1, page_size=10)
            assert len(result) == 1

    def test_get_all_tasks_with_pagination(self, task_service, mock_db):
        """测试获取所有任务（分页）"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "title": "任务1"},
            {"id": 2, "title": "任务2"}
        ]
        with patch("services.task_service.db", mock_db):
            result = task_service.get_all_tasks(page=1, page_size=10)
            assert len(result) == 2

    def test_get_tasks_by_status(self, task_service, mock_db):
        """测试按状态获取任务"""
        mock_db.fetch_all.return_value = [
            {"id": 1, "title": "任务1", "status": "todo"},
            {"id": 2, "title": "任务2", "status": "todo"}
        ]
        with patch("services.task_service.db", mock_db):
            result = task_service.get_tasks_by_status("todo")
            assert len(result) == 2
            assert all(t["status"] == "todo" for t in result)

    def test_get_tasks_by_status_pagination(self, task_service, mock_db):
        """测试按状态获取任务（分页）"""
        mock_db.fetch_all.return_value = [{"id": 1, "title": "任务1", "status": "done"}]
        with patch("services.task_service.db", mock_db):
            result = task_service.get_tasks_by_status("done", page=1, page_size=10)
            assert len(result) == 1

    def test_get_total_tasks(self, task_service, mock_db):
        """测试获取任务总数"""
        mock_db.fetch_one.return_value = {"count": 50}
        with patch("services.task_service.db", mock_db):
            result = task_service.get_total_tasks()
            assert result == 50

    def test_get_total_tasks_by_assignee(self, task_service, mock_db):
        """测试获取用户任务总数"""
        mock_db.fetch_one.return_value = {"count": 10}
        with patch("services.task_service.db", mock_db):
            result = task_service.get_total_tasks_by_assignee(1)
            assert result == 10

    def test_get_total_tasks_by_status(self, task_service, mock_db):
        """测试获取状态任务总数"""
        mock_db.fetch_one.return_value = {"count": 5}
        with patch("services.task_service.db", mock_db):
            result = task_service.get_total_tasks_by_status("todo")
            assert result == 5

    def test_create_task_success(self, task_service, mock_db):
        """测试创建任务成功"""
        from data.models.task import TaskCreate

        mock_db.insert.return_value = 1

        with patch("services.task_service.db", mock_db):
            task_data = TaskCreate(
                title="新任务",
                description="这是一个新任务",
                priority="high",
                assignee_id=1
            )
            result = task_service.create_task(task_data)
            assert result == 1
            mock_db.insert.assert_called_once()

    def test_create_task_default_status(self, task_service, mock_db):
        """测试创建任务默认状态为todo"""
        from data.models.task import TaskCreate

        mock_db.insert.return_value = 1

        with patch("services.task_service.db", mock_db):
            task_data = TaskCreate(
                title="新任务",
                description="描述",
                priority="low",
                assignee_id=1
            )
            result = task_service.create_task(task_data)
            assert result == 1
            call_args = mock_db.insert.call_args
            assert call_args[0][1]["status"] == "todo"

    def test_update_task_success(self, task_service, mock_db):
        """测试更新任务成功"""
        from data.models.task import TaskUpdate

        mock_db.update.return_value = 1

        with patch("services.task_service.db", mock_db):
            task_data = TaskUpdate(title="更新标题", status="in_progress")
            result = task_service.update_task(1, task_data)
            assert result is True

    def test_update_task_partial(self, task_service, mock_db):
        """测试部分更新任务"""
        from data.models.task import TaskUpdate

        mock_db.update.return_value = 1

        with patch("services.task_service.db", mock_db):
            task_data = TaskUpdate(priority="low")
            result = task_service.update_task(1, task_data)
            assert result is True

    def test_update_task_no_changes(self, task_service, mock_db):
        """测试无更新内容"""
        from data.models.task import TaskUpdate

        with patch("services.task_service.db", mock_db):
            task_data = TaskUpdate()
            result = task_service.update_task(1, task_data)
            assert result is False

    def test_update_task_status(self, task_service, mock_db):
        """测试更新任务状态"""
        mock_db.update.return_value = 1
        with patch("services.task_service.db", mock_db):
            result = task_service.update_task_status(1, "done")
            assert result is True

    def test_update_task_status_values(self, task_service, mock_db):
        """测试各种任务状态更新"""
        statuses = ["todo", "in_progress", "done", "cancelled"]
        mock_db.update.return_value = 1
        with patch("services.task_service.db", mock_db):
            for status in statuses:
                result = task_service.update_task_status(1, status)
                assert result is True

    def test_delete_task_success(self, task_service, mock_db):
        """测试删除任务成功"""
        mock_db.delete.return_value = 1
        with patch("services.task_service.db", mock_db):
            result = task_service.delete_task(1)
            assert result is True
            mock_db.delete.assert_called_once_with("tasks", "id = ?", [1])

    def test_delete_task_not_found(self, task_service, mock_db):
        """测试删除任务不存在"""
        mock_db.delete.return_value = 0
        with patch("services.task_service.db", mock_db):
            result = task_service.delete_task(999)
            assert result is False
