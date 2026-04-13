from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Priority(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class TaskStatus(str, Enum):
    PENDING = "pending"
    PARSING = "parsing"
    GENERATING = "generating"
    DONE = "done"
    FAILED = "failed"


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


class TestCase(BaseModel):
    id: str
    suite1: str = Field(..., max_length=30)
    suite2: Optional[str] = Field(None, max_length=30)
    suite3: Optional[str] = Field(None, max_length=30)
    title: str = Field(..., max_length=100)
    priority: Priority = Priority.P1
    tags: list[str] = Field(default_factory=list)
    precondition: Optional[str] = None
    steps: Optional[str] = None
    expected: Optional[str] = None
    remark: Optional[str] = None
    # Validation warnings
    warnings: list[str] = Field(default_factory=list)


class ParsedFeature(BaseModel):
    module: str
    sub_module: Optional[str] = None
    description: str
    acceptance_criteria: list[str] = Field(default_factory=list)
    input_constraints: list[dict] = Field(default_factory=list)
    ui_elements: list[dict] = Field(default_factory=list)
    interaction_flows: list[str] = Field(default_factory=list)
    states: list[str] = Field(default_factory=list)


class GenerationTask(BaseModel):
    task_id: str
    status: TaskStatus = TaskStatus.PENDING
    progress: int = 0
    message: str = ""
    test_cases: list[TestCase] = Field(default_factory=list)
    scripts: dict[str, str] = Field(default_factory=dict)  # suite_name -> script_content
    error: Optional[str] = None
