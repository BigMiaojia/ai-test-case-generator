"""
test_api.py  ——  FastAPI 接口集成测试（使用 TestClient，无需真实服务器）
覆盖：上传格式校验、任务状态查询、用例 CRUD、Excel 下载、脚本 CRUD
"""
import io
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock

# 在 import main 前确保环境变量已设置（conftest.py 已处理）
from main import app
from app.core.models import TestCase, GenerationTask, TaskStatus
from app.core import store

client = TestClient(app)


# ─── 工具函数 ───────────────────────────────────────────────

def _make_task_with_cases(task_id: str, n: int = 3) -> GenerationTask:
    task = GenerationTask(task_id=task_id, status=TaskStatus.DONE, progress=100)
    task.test_cases = [
        TestCase(
            id=f"tc{i:03d}", suite1="登录模块", suite2="登录页",
            title=f"测试用例{i}", priority="P1", tags=["功能"]
        )
        for i in range(n)
    ]
    task.scripts = {"test_login.py": "import pytest\n\ndef test_login(page):\n    pass\n"}
    store.save_task(task)
    return task


# ─── 上传接口测试 ────────────────────────────────────────────

class TestUploadAPI:
    def test_upload_unsupported_format_returns_400(self):
        """上传不支持的格式应返回 400"""
        files = {"prd_files": ("test.txt", b"content", "text/plain")}
        resp = client.post("/api/upload", files=files)
        assert resp.status_code == 400
        assert "不支持" in resp.json()["detail"]

    def test_upload_valid_image_returns_task_id(self):
        """上传合法图片应返回 task_id，并启动后台任务"""
        # Mock the background pipeline to avoid real AI calls
        with patch("app.api.upload._pipeline", new_callable=AsyncMock) as mock_pipeline:
            png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100  # minimal PNG header
            files = {"prd_files": ("prd.png", png_bytes, "image/png")}
            resp = client.post("/api/upload", files=files)
            assert resp.status_code == 200
            data = resp.json()
            assert "task_id" in data
            assert len(data["task_id"]) > 0

    def test_upload_docx_accepted(self):
        with patch("app.api.upload._pipeline", new_callable=AsyncMock):
            docx_bytes = b"PK" + b"\x00" * 50  # minimal zip/docx magic bytes
            files = {"prd_files": ("prd.docx", docx_bytes,
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            resp = client.post("/api/upload", files=files)
            assert resp.status_code == 200

    def test_upload_pdf_accepted(self):
        with patch("app.api.upload._pipeline", new_callable=AsyncMock):
            pdf_bytes = b"%PDF-1.4" + b"\x00" * 50
            files = {"prd_files": ("prd.pdf", pdf_bytes, "application/pdf")}
            resp = client.post("/api/upload", files=files)
            assert resp.status_code == 200


# ─── 任务状态接口测试 ─────────────────────────────────────────

class TestTaskStatusAPI:
    def test_get_status_nonexistent_task_returns_404(self):
        resp = client.get("/api/task/nonexistent/status")
        assert resp.status_code == 404

    def test_get_status_existing_task_returns_fields(self):
        task = GenerationTask(task_id="status-test-001", status=TaskStatus.DONE,
                              progress=100, message="完成")
        store.save_task(task)
        resp = client.get("/api/task/status-test-001/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["task_id"] == "status-test-001"
        assert data["status"] == "done"
        assert data["progress"] == 100


# ─── 用例查询 & 更新接口 ──────────────────────────────────────

class TestCasesAPI:
    def test_get_cases_nonexistent_task_returns_404(self):
        resp = client.get("/api/task/no-such-task/cases")
        assert resp.status_code == 404

    def test_get_cases_returns_list(self):
        task = _make_task_with_cases("cases-get-001", n=3)
        resp = client.get("/api/task/cases-get-001/cases")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["cases"]) == 3

    def test_update_cases_replaces_all(self):
        task = _make_task_with_cases("cases-put-001", n=3)
        new_cases = [
            {"id": "new1", "suite1": "新模块", "title": "新用例",
             "priority": "P0", "tags": [], "warnings": []}
        ]
        resp = client.put("/api/task/cases-put-001/cases", json=new_cases)
        assert resp.status_code == 200
        assert resp.json()["case_count"] == 1

        # Verify store updated
        updated = store.get_task("cases-put-001")
        assert len(updated.test_cases) == 1
        assert updated.test_cases[0].title == "新用例"


# ─── Excel 下载接口 ───────────────────────────────────────────

class TestExportAPI:
    def test_export_nonexistent_task_returns_404(self):
        resp = client.get("/api/task/no-task/export")
        assert resp.status_code == 404

    def test_export_empty_cases_returns_400(self):
        task = GenerationTask(task_id="export-empty-001", status=TaskStatus.DONE)
        store.save_task(task)
        resp = client.get("/api/task/export-empty-001/export")
        assert resp.status_code == 400
        assert "没有测试用例" in resp.json()["detail"]

    def test_export_returns_xlsx_content_type(self):
        task = _make_task_with_cases("export-ok-001", n=2)
        resp = client.get("/api/task/export-ok-001/export")
        assert resp.status_code == 200
        assert "spreadsheetml" in resp.headers["content-type"]
        assert resp.headers["content-disposition"].startswith("attachment")

    def test_export_file_has_content(self):
        task = _make_task_with_cases("export-content-001", n=5)
        resp = client.get("/api/task/export-content-001/export")
        assert len(resp.content) > 1000  # Excel file should have meaningful size


# ─── 脚本查询 & 更新接口 ──────────────────────────────────────

class TestScriptsAPI:
    def test_get_scripts_nonexistent_returns_404(self):
        resp = client.get("/api/task/no-task/scripts")
        assert resp.status_code == 404

    def test_get_scripts_returns_dict(self):
        task = _make_task_with_cases("scripts-get-001")
        resp = client.get("/api/task/scripts-get-001/scripts")
        assert resp.status_code == 200
        scripts = resp.json()["scripts"]
        assert "test_login.py" in scripts

    def test_update_scripts(self):
        task = _make_task_with_cases("scripts-put-001")
        new_scripts = {"test_updated.py": "def test_x(): pass"}
        resp = client.put("/api/task/scripts-put-001/scripts", json=new_scripts)
        assert resp.status_code == 200
        assert resp.json()["script_count"] == 1


# ─── 健康检查 ────────────────────────────────────────────────

class TestHealthCheck:
    def test_health_endpoint_returns_ok(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
