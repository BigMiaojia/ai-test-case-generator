"""
Execute API + WebSocket log streaming
Tasks 8.8, 8.9
"""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from app.core.store import get_task
from app.executor.test_executor import run_scripts, get_execution, list_executions

router = APIRouter()


@router.post("/task/{task_id}/execute")
async def trigger_execution(task_id: str):
    """Task 8.8: Trigger test script execution."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if not task.scripts:
        raise HTTPException(status_code=400, detail="没有脚本可执行")

    exec_id = await run_scripts(task_id, task.scripts)
    return {"exec_id": exec_id, "message": "执行已启动", "task_id": task_id}


@router.websocket("/ws/task/{task_id}/logs")
async def websocket_logs(websocket: WebSocket, task_id: str):
    """Task 8.9: WebSocket endpoint for real-time execution logs."""
    await websocket.accept()
    try:
        # Send queued log messages as they come in
        import asyncio

        log_queue: list[str] = []

        def log_callback(msg: str):
            log_queue.append(msg)

        # Check if there's a running execution for this task
        executions = list_executions(task_id)
        running = [e for e in executions if e["status"] == "running"]

        if not running:
            await websocket.send_text('{"type":"error","message":"没有正在执行的任务"}')
            return

        exec_id = running[0]["exec_id"]

        # Poll logs from execution state
        last_len = 0
        while True:
            exec_info = get_execution(exec_id)
            if not exec_info:
                break

            logs = exec_info.get("logs", [])
            if len(logs) > last_len:
                for line in logs[last_len:]:
                    await websocket.send_text(
                        f'{{"type":"log","line":{line!r},"passed":{exec_info["passed"]},'
                        f'"failed":{exec_info["failed"]},"skipped":{exec_info["skipped"]}}}'
                    )
                last_len = len(logs)

            if exec_info["status"] == "done":
                import json
                await websocket.send_text(json.dumps({
                    "type": "done",
                    "passed": exec_info["passed"],
                    "failed": exec_info["failed"],
                    "skipped": exec_info["skipped"],
                    "report_url": f"/reports/{exec_id}",
                }))
                break

            await asyncio.sleep(0.5)

    except WebSocketDisconnect:
        pass
