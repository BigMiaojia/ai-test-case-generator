"""Reports API - Task 8.10"""
from fastapi import APIRouter, HTTPException
from app.executor.test_executor import list_executions, get_execution

router = APIRouter()


@router.get("/task/{task_id}/reports")
async def get_reports(task_id: str):
    """Task 8.10: List all execution reports for a task."""
    executions = list_executions(task_id)
    return {
        "task_id": task_id,
        "reports": sorted(executions, key=lambda e: e["started_at"], reverse=True),
    }


@router.get("/task/{task_id}/reports/{exec_id}")
async def get_report_detail(task_id: str, exec_id: str):
    """Get detail of a specific execution report."""
    exec_info = get_execution(exec_id)
    if not exec_info or exec_info.get("task_id") != task_id:
        raise HTTPException(status_code=404, detail="报告不存在")
    return exec_info
