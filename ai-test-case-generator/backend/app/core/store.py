"""In-memory task store (production can swap to Redis/DB)"""
import json
import os
from app.core.models import GenerationTask

_store: dict[str, GenerationTask] = {}


def save_task(task: GenerationTask):
    _store[task.task_id] = task


def get_task(task_id: str) -> GenerationTask | None:
    return _store.get(task_id)


def all_tasks() -> list[GenerationTask]:
    return list(_store.values())
