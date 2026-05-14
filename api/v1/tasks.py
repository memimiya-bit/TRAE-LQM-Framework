"""任务API路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from services.task_service import task_service
from services.user_service import user_service
from data.models.task import TaskCreate, TaskUpdate, TaskResponse
from api.middleware.auth import get_current_user, get_current_admin
from utils.response import ResponseModel, PaginatedResponse

router = APIRouter(prefix="/tasks", tags=["任务管理"])

@router.post("/", response_model=ResponseModel[TaskResponse])
async def create_task(task_data: TaskCreate, current_user: dict = Depends(get_current_user)):
    """创建任务"""
    # 如果指定了执行者，验证用户存在
    if task_data.assignee_id:
        user = user_service.get_user_by_id(task_data.assignee_id)
        if not user:
            raise HTTPException(status_code=400, detail="执行者不存在")
    
    task_id = task_service.create_task(task_data)
    task = task_service.get_task_by_id(task_id)
    return ResponseModel.success(data=task, message="任务创建成功")

@router.get("/", response_model=PaginatedResponse[TaskResponse])
async def get_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    current_user: dict = Depends(get_current_admin)
):
    """获取所有任务（管理员）"""
    if status:
        tasks = task_service.get_tasks_by_status(status, page, page_size)
        total = task_service.get_total_tasks_by_status(status)
    else:
        tasks = task_service.get_all_tasks(page, page_size)
        total = task_service.get_total_tasks()
    return PaginatedResponse.success(tasks, total, page, page_size)

@router.get("/my", response_model=PaginatedResponse[TaskResponse])
async def get_my_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户任务"""
    tasks = task_service.get_tasks_by_assignee(current_user["id"], page, page_size)
    total = task_service.get_total_tasks_by_assignee(current_user["id"])
    return PaginatedResponse.success(tasks, total, page, page_size)

@router.get("/{task_id}", response_model=ResponseModel[TaskResponse])
async def get_task(task_id: int, current_user: dict = Depends(get_current_user)):
    """获取任务详情"""
    task = task_service.get_task_by_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 只能查看自己的任务或管理员可查看所有
    if task["assignee_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权访问")
    
    return ResponseModel.success(data=task)

@router.put("/{task_id}", response_model=ResponseModel[TaskResponse])
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新任务"""
    task = task_service.get_task_by_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 只能更新自己的任务或管理员可更新所有
    if task["assignee_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    
    # 如果更新执行者，验证用户存在
    if task_data.assignee_id:
        user = user_service.get_user_by_id(task_data.assignee_id)
        if not user:
            raise HTTPException(status_code=400, detail="执行者不存在")
    
    success = task_service.update_task(task_id, task_data)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    task = task_service.get_task_by_id(task_id)
    return ResponseModel.success(data=task, message="更新成功")

@router.patch("/{task_id}/status", response_model=ResponseModel[TaskResponse])
async def update_task_status(
    task_id: int,
    status: str,
    current_user: dict = Depends(get_current_user)
):
    """更新任务状态"""
    valid_status = ["todo", "in_progress", "review", "done"]
    if status not in valid_status:
        raise HTTPException(status_code=400, detail=f"无效状态，可选: {valid_status}")
    
    task = task_service.get_task_by_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 只能更新自己的任务或管理员可更新所有
    if task["assignee_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    
    success = task_service.update_task_status(task_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    task = task_service.get_task_by_id(task_id)
    return ResponseModel.success(data=task, message="状态更新成功")

@router.delete("/{task_id}", response_model=ResponseModel[dict])
async def delete_task(task_id: int, current_user: dict = Depends(get_current_admin)):
    """删除任务（管理员）"""
    success = task_service.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    return ResponseModel.success(data={"id": task_id}, message="删除成功")
