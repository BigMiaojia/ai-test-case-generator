"""
Upload API + Full pipeline orchestration
Tasks 8.1, 8.2
"""
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.models import GenerationTask, TaskStatus
from app.core.store import get_task, save_task
from app.parsers.document_parser import parse_prd_document, validate_file_format
from app.parsers.ui_parser import parse_ui_screenshots
from app.generators.test_case_generator import generate_test_cases
from app.generators.script_generator import generate_scripts

router = APIRouter()


async def _pipeline(task_id: str, prd_paths: list[tuple[str, str]], ui_paths: list[str]):
    """Background pipeline: parse → generate cases → generate scripts."""
    task = get_task(task_id)
    if not task:
        return

    try:
        # Step 1: Parse PRD documents
        task.status = TaskStatus.PARSING
        task.progress = 10
        task.message = "正在解析 PRD 文档..."
        save_task(task)

        all_features = []
        for file_path, filename in prd_paths:
            features = await parse_prd_document(file_path, filename)
            all_features.extend(features)

        task.progress = 40
        task.message = "正在解析 UI 截图..."
        save_task(task)

        # Step 2: Parse UI screenshots
        ui_data_list = []
        if ui_paths:
            ui_data_list = await parse_ui_screenshots(ui_paths)

        # Step 3: Generate test cases
        task.status = TaskStatus.GENERATING
        task.progress = 60
        task.message = "正在生成测试用例..."
        save_task(task)

        cases = await generate_test_cases(all_features, ui_data_list)
        task.test_cases = cases
        task.progress = 80
        task.message = "正在生成自动化脚本..."
        save_task(task)

        # Step 4: Generate scripts
        scripts = await generate_scripts(cases)
        task.scripts = scripts
        task.progress = 100
        task.status = TaskStatus.DONE
        task.message = f"完成！共生成 {len(cases)} 条用例，{len(scripts)} 个脚本文件"
        save_task(task)

    except Exception as e:
        task.status = TaskStatus.FAILED
        task.error = str(e)
        task.message = f"生成失败：{str(e)}"
        save_task(task)


@router.post("/upload")
async def upload_files(
    background_tasks: BackgroundTasks,
    prd_files: list[UploadFile] = File(..., description="PRD 文档（Word/PDF/截图）"),
    ui_files: list[UploadFile] = File(default=[], description="UI 截图（可选）"),
):
    """Task 8.1: Upload PRD + UI files and start pipeline."""
    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    task_id = str(uuid.uuid4())[:8]
    task_dir = upload_dir / task_id
    task_dir.mkdir(parents=True, exist_ok=True)

    prd_paths = []
    for f in prd_files:
        try:
            validate_file_format(f.filename)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        dest = task_dir / f.filename
        dest.write_bytes(await f.read())
        prd_paths.append((str(dest), f.filename))

    ui_paths = []
    for f in ui_files:
        dest = task_dir / f"ui_{f.filename}"
        dest.write_bytes(await f.read())
        ui_paths.append(str(dest))

    task = GenerationTask(task_id=task_id)
    save_task(task)

    background_tasks.add_task(_pipeline, task_id, prd_paths, ui_paths)

    return {"task_id": task_id, "message": "文件上传成功，开始解析..."}


@router.get("/task/{task_id}/status")
async def get_task_status(task_id: str):
    """Task 8.2: Get task status and progress."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {
        "task_id": task.task_id,
        "status": task.status,
        "progress": task.progress,
        "message": task.message,
        "error": task.error,
        "case_count": len(task.test_cases),
        "script_count": len(task.scripts),
    }
