"""Export API - Task 8.5"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from app.core.store import get_task
from app.exporters.excel_exporter import export_to_excel

router = APIRouter()


@router.get("/task/{task_id}/export")
async def export_excel(task_id: str):
    """Task 8.5: Export test cases to Excel file."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if not task.test_cases:
        raise HTTPException(status_code=400, detail="没有测试用例可导出")

    excel_bytes, filename = export_to_excel(task.test_cases)
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
