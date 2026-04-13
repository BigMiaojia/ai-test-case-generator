"""Scripts API - Tasks 8.6, 8.7"""
from fastapi import APIRouter, HTTPException
from app.core.store import get_task, save_task

router = APIRouter()


@router.get("/task/{task_id}/scripts")
async def get_scripts(task_id: str):
    """Task 8.6: Get generated scripts."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"task_id": task_id, "scripts": task.scripts}


@router.put("/task/{task_id}/scripts")
async def update_scripts(task_id: str, scripts: dict[str, str]):
    """Task 8.7: Update scripts after human review."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    task.scripts = scripts
    save_task(task)
    return {"task_id": task_id, "script_count": len(scripts), "message": "脚本已更新"}
