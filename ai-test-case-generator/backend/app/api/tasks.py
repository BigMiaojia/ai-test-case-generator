"""
Test Cases API: CRUD for test cases
Tasks 8.3, 8.4
"""
from fastapi import APIRouter, HTTPException
from app.core.store import get_task, save_task
from app.core.models import TestCase

router = APIRouter()


@router.get("/task/{task_id}/cases")
async def get_cases(task_id: str):
    """Task 8.3: Get all test cases for a task."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"task_id": task_id, "cases": [c.model_dump() for c in task.test_cases]}


@router.put("/task/{task_id}/cases")
async def update_cases(task_id: str, cases: list[TestCase]):
    """Task 8.4: Update (replace) all test cases for a task."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    task.test_cases = cases
    save_task(task)
    return {"task_id": task_id, "case_count": len(cases), "message": "用例已更新"}
