from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="TaskFlow CI/CD — FastAPI + Jinja2",
    description=(
        "Full-stack FastAPI Task Manager with Glassmorphism Jinja2 UI "
        "and GitHub Actions CI/CD"
    ),
    version="2.0.0",
)

# Mount local media folder so all icons and illustrations load offline reliably
app.mount("/media", StaticFiles(directory=str(BASE_DIR / "media")), name="media")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class Task(TaskCreate):
    id: int
    completed: bool = False


# In-memory store with starter sample tasks
tasks_db: List[Task] = [
    Task(id=1, title="Configure GitHub Actions Workflow", priority="high", completed=True),
    Task(id=2, title="Write Automated Pytest Suite", priority="medium", completed=False),
]
next_id: int = 3


def reset_db() -> None:
    """Helper to reset database state cleanly during automated test runs."""
    global tasks_db, next_id
    tasks_db = []
    next_id = 1


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    total = len(tasks_db)
    completed_count = sum(1 for t in tasks_db if t.completed)
    pending_count = total - completed_count
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "tasks": tasks_db,
            "stats": {
                "total": total,
                "completed": completed_count,
                "pending": pending_count,
            },
        },
    )


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "taskflow-ci-cd"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskCreate):
    global next_id
    task = Task(
        id=next_id,
        title=payload.title,
        priority=payload.priority,
        completed=False,
    )
    tasks_db.append(task)
    next_id += 1
    return task


@app.get("/tasks", response_model=List[Task])
def list_tasks(completed: Optional[bool] = None):
    if completed is None:
        return tasks_db
    return [task for task in tasks_db if task.completed == completed]


@app.patch("/tasks/{task_id}/complete", response_model=Task)
def toggle_task_completed(task_id: int):
    for task in tasks_db:
        if task.id == task_id:
            task.completed = not task.completed
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    for index, task in enumerate(tasks_db):
        if task.id == task_id:
            tasks_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Task not found")
