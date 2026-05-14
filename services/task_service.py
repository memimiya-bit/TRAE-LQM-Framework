"""任务服务模块"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from data.database import db
from data.models.task import TaskCreate, TaskUpdate
from utils.logger import logger

class TaskService:
    """任务服务类"""
    
    def get_task_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取任务"""
        return db.fetch_one("SELECT * FROM tasks WHERE id = ?", [task_id])
    
    def get_tasks_by_assignee(self, assignee_id: int, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取用户任务列表"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM tasks WHERE assignee_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [assignee_id, page_size, offset]
        )
    
    def get_all_tasks(self, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取所有任务（分页）"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [page_size, offset]
        )
    
    def get_tasks_by_status(self, status: str, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """按状态获取任务"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [status, page_size, offset]
        )
    
    def get_total_tasks(self) -> int:
        """获取任务总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM tasks")
        return result["count"] if result else 0
    
    def get_total_tasks_by_assignee(self, assignee_id: int) -> int:
        """获取用户任务总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM tasks WHERE assignee_id = ?", [assignee_id])
        return result["count"] if result else 0
    
    def get_total_tasks_by_status(self, status: str) -> int:
        """获取状态任务总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM tasks WHERE status = ?", [status])
        return result["count"] if result else 0
    
    def create_task(self, task_data: TaskCreate) -> int:
        """创建任务"""
        data = {
            "title": task_data.title,
            "description": task_data.description,
            "status": "todo",
            "priority": task_data.priority,
            "assignee_id": task_data.assignee_id,
            "due_date": task_data.due_date
        }
        task_id = db.insert("tasks", data)
        logger.info(f"任务创建成功: {task_id}")
        return task_id
    
    def update_task(self, task_id: int, task_data: TaskUpdate) -> bool:
        """更新任务"""
        data = {}
        if task_data.title:
            data["title"] = task_data.title
        if task_data.description:
            data["description"] = task_data.description
        if task_data.status:
            data["status"] = task_data.status
        if task_data.priority:
            data["priority"] = task_data.priority
        if task_data.assignee_id:
            data["assignee_id"] = task_data.assignee_id
        if task_data.due_date:
            data["due_date"] = task_data.due_date
        
        if data:
            data["updated_at"] = datetime.now()
            rowcount = db.update("tasks", data, "id = ?", [task_id])
            return rowcount > 0
        return False
    
    def update_task_status(self, task_id: int, status: str) -> bool:
        """更新任务状态"""
        data = {
            "status": status,
            "updated_at": datetime.now()
        }
        rowcount = db.update("tasks", data, "id = ?", [task_id])
        if rowcount > 0:
            logger.info(f"任务状态更新: {task_id} -> {status}")
        return rowcount > 0
    
    def delete_task(self, task_id: int) -> bool:
        """删除任务"""
        rowcount = db.delete("tasks", "id = ?", [task_id])
        if rowcount > 0:
            logger.info(f"任务删除成功: {task_id}")
        return rowcount > 0

# 创建全局任务服务实例
task_service = TaskService()
