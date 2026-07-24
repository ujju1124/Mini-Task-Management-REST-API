"""
Main FastAPI application with all API endpoints.
This is the entry point that defines the REST API routes.
"""

from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from models import Task, TaskCreate, TaskUpdate, TaskStatus, TaskPriority
from storage import task_storage

app = FastAPI(
    title="Mini Task Management API",
    description="A simple REST API for managing tasks",
    version="1.0.0"
)


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate):
    """
    Create a new task.
    Returns 201 (Created) on success.
    Returns 422 (Unprocessable Entity) if validation fails (FastAPI handles this automatically).
    """
    task = task_storage.create_task(task_data)
    return task


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    sort_by: str = Query("created_at", description="Field to sort by (created_at, priority, title, status)"),
    sort_desc: bool = Query(False, description="Sort in descending order if true")
):
    """
    Get all tasks with optional filtering and sorting.
    
    Query parameters:
    - status: Filter tasks by status (todo, in_progress, done)
    - priority: Filter tasks by priority (low, medium, high)
    - sort_by: Sort by field name (default: created_at)
    - sort_desc: Sort descending if true, ascending if false (default: false)
    """
    # Validate sort_by field - only allow safe fields
    allowed_sort_fields = ["created_at", "updated_at", "priority", "title", "status"]
    if sort_by not in allowed_sort_fields:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid sort_by field. Allowed: {', '.join(allowed_sort_fields)}"
        )
    
    tasks = task_storage.get_all_tasks(
        status_filter=status,
        priority_filter=priority,
        sort_by=sort_by,
        sort_desc=sort_desc
    )
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """
    Get a single task by ID.
    Returns 404 (Not Found) if task doesn't exist.
    """
    task = task_storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_update: TaskUpdate):
    """
    Update an existing task (partial update - only send fields you want to change).
    Returns 404 (Not Found) if task doesn't exist.
    Returns 422 (Unprocessable Entity) if validation fails.
    """
    task = task_storage.update_task(task_id, task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """
    Delete a task.
    Returns 204 (No Content) on success.
    Returns 404 (Not Found) if task doesn't exist.
    """
    deleted = task_storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    # For 204, we return None (no content in response body)
    return None


@app.get("/")
def root():
    """Welcome endpoint with API info"""
    return {
        "message": "Welcome to Mini Task Management API",
        "docs": "/docs",
        "endpoints": {
            "create_task": "POST /tasks",
            "list_tasks": "GET /tasks",
            "get_task": "GET /tasks/{id}",
            "update_task": "PUT /tasks/{id}",
            "delete_task": "DELETE /tasks/{id}"
        }
    }
