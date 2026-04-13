"""
Test Executor: Run Playwright scripts, stream logs via WebSocket, generate Allure reports
Tasks 7.1 ~ 7.6
"""
import asyncio
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator, Callable

from app.core.config import get_settings

# ─────────────────────────────────────────────────────────────
# Execution state store (in-memory)
# ─────────────────────────────────────────────────────────────

_executions: dict[str, dict] = {}


def get_execution(exec_id: str) -> dict | None:
    return _executions.get(exec_id)


def list_executions(task_id: str) -> list[dict]:
    return [e for e in _executions.values() if e.get("task_id") == task_id]


# ─────────────────────────────────────────────────────────────
# Task 7.1: Async execution via subprocess
# ─────────────────────────────────────────────────────────────

async def run_scripts(
    task_id: str,
    scripts: dict[str, str],
    log_callback: Callable[[str], None] | None = None,
) -> str:
    """
    Task 7.1: Execute Playwright scripts in a temp directory.
    Returns exec_id.
    """
    settings = get_settings()
    exec_id = str(uuid.uuid4())[:8]
    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    exec_dir = reports_dir / exec_id
    exec_dir.mkdir(parents=True, exist_ok=True)

    allure_results_dir = exec_dir / "allure-results"
    screenshots_dir = exec_dir / "screenshots"
    allure_results_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    # Write script files
    for filename, content in scripts.items():
        (exec_dir / filename).write_text(content, encoding="utf-8")

    # Write conftest.py for allure + screenshots
    conftest = f'''import pytest
import allure
from pathlib import Path

@pytest.fixture(autouse=True)
def attach_screenshot_on_failure(page, request):
    yield
    if request.node.rep_call.failed:
        screenshot = page.screenshot()
        allure.attach(screenshot, name="failure_screenshot", attachment_type=allure.attachment_type.PNG)
'''
    (exec_dir / "conftest.py").write_text(conftest, encoding="utf-8")

    execution_record = {
        "exec_id": exec_id,
        "task_id": task_id,
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "finished_at": None,
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "report_path": str(exec_dir / "allure-report"),
        "logs": [],
    }
    _executions[exec_id] = execution_record

    # Run pytest asynchronously
    asyncio.create_task(_run_pytest(
        exec_id, exec_dir, allure_results_dir, log_callback
    ))

    return exec_id


async def _run_pytest(
    exec_id: str,
    exec_dir: Path,
    allure_results_dir: Path,
    log_callback: Callable[[str], None] | None,
):
    """Task 7.2: Run pytest and stream output."""
    cmd = [
        "python", "-m", "pytest",
        str(exec_dir),
        f"--alluredir={allure_results_dir}",
        "--tb=short",
        "-v",
        "--no-header",
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
        cwd=str(exec_dir),
    )

    passed = failed = skipped = 0

    async for line_bytes in proc.stdout:
        line = line_bytes.decode("utf-8", errors="replace").rstrip()
        _executions[exec_id]["logs"].append(line)

        # Parse pass/fail counts from pytest output
        if " PASSED" in line:
            passed += 1
        elif " FAILED" in line:
            failed += 1
        elif " SKIPPED" in line:
            skipped += 1

        _executions[exec_id].update({"passed": passed, "failed": failed, "skipped": skipped})

        if log_callback:
            log_callback(json.dumps({"type": "log", "line": line, "passed": passed,
                                     "failed": failed, "skipped": skipped}))

    await proc.wait()

    # Task 7.3: Generate Allure report
    await _generate_allure_report(exec_id, allure_results_dir, exec_dir)

    _executions[exec_id].update({
        "status": "done",
        "finished_at": datetime.now().isoformat(),
    })

    if log_callback:
        log_callback(json.dumps({
            "type": "done",
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "report_url": f"/reports/{exec_id}",
        }))

    # Task 7.5: Cleanup old executions (keep latest MAX_REPORTS)
    _cleanup_old_reports(exec_id)


async def _generate_allure_report(exec_id: str, results_dir: Path, exec_dir: Path):
    """Task 7.3: Generate Allure HTML report."""
    report_dir = exec_dir / "allure-report"
    try:
        proc = await asyncio.create_subprocess_exec(
            "allure", "generate", str(results_dir),
            "-o", str(report_dir),
            "--clean",
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        await proc.wait()
        _executions[exec_id]["report_path"] = str(report_dir)
    except FileNotFoundError:
        # allure CLI not installed, skip report generation
        _executions[exec_id]["report_path"] = None


def _cleanup_old_reports(current_exec_id: str):
    """Task 7.5: Keep only MAX_REPORTS latest executions per each task_id."""
    settings = get_settings()
    task_id = _executions[current_exec_id]["task_id"]
    task_execs = sorted(
        [e for e in _executions.values() if e["task_id"] == task_id],
        key=lambda e: e["started_at"],
    )
    if len(task_execs) > settings.max_reports:
        to_remove = task_execs[: len(task_execs) - settings.max_reports]
        for old in to_remove:
            _executions.pop(old["exec_id"], None)
            old_dir = Path(settings.reports_dir) / old["exec_id"]
            if old_dir.exists():
                shutil.rmtree(old_dir, ignore_errors=True)
