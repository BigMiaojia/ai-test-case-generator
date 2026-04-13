from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import upload, tasks, export, scripts, execute, reports

app = FastAPI(title="AI Test Case Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(export.router, prefix="/api")
app.include_router(scripts.router, prefix="/api")
app.include_router(execute.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
