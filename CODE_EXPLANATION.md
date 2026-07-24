# Code Explanation - Mini Task Management REST API

This document provides a comprehensive explanation of all files and code in this project.

---

## 📁 Project Structure

```
Mini_Task_Management/
├── main.py              # FastAPI application with REST endpoints
├── models.py            # Pydantic models for data validation
├── storage.py           # In-memory storage implementation
├── test_api.py          # Comprehensive test suite
├── requirements.txt     # Python dependencies
├── README.md           # Project documentation
├── CHANGES.md          # Explanation of Enum to Literal change
├── EXAMPLE_REQUESTS.md # Ready-to-use API examples
└── CODE_EXPLANATION.md # This file
```

---

## 📄 File-by-File Breakdown

### 1. **models.py** - Data Models and Validation

This file defines the structure of tasks and validation rules using Pydantic.

#### **Imports:**
```python
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict
```

- `datetime` - For timestamps
- `Literal` - For restricting field values to specific strings
- `BaseModel` - Base class for Pydantic models (auto-validation)
- `Field` - For field constraints (e.g., min_length)
- `field_validator` - Custom validation decorator

#### **Type Definitions:**
```python
TaskStatus = Literal["todo", "in_progress", "done"]
TaskPriority = Literal["low", "medium", "high"]
```

**What it does:**
- Creates type aliases that only accept specific string values
- Provides compile-time type checking
- Auto-validates at runtime via Pydantic

**Why Literal?**
- Type-safe: IDEs and type checkers know the allowed values
- Auto-documented: Swagger UI shows the allowed values
- Validated: Pydantic rejects invalid values automatically

#### **TaskCreate Model:**
```python
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    status: Optional[TaskStatus] = "todo"
    priority: Optional[TaskPriority] = "medium"
    
    @field_validator('title')
    @classmethod
    def title_must_not_be_only_whitespace(cls, v):
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or only whitespace')
        return v.strip()
```

**Purpose:** Validates data when creating a new task

**Fields:**
- `title` - Required (`...`), minimum length 1, validated to not be whitespace
- `status` - Optional with default "todo"
- `priority` - Optional with default "medium"

**Custom Validator:**
- Rejects empty strings or whitespace-only strings
- Strips extra whitespace from valid titles
- Runs automatically when Pydantic validates the model

#### **TaskUpdate Model:**
```python
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    
    @field_validator('title')
    @classmethod
    def title_must_not_be_only_whitespace(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Title cannot be empty or only whitespace')
        return v.strip() if v else v
```

**Purpose:** Validates partial updates (all fields optional)

**Why all fields are optional:**
- Allows updating only specific fields
- Example: Send `{"status": "done"}` to only update status
- Other fields remain unchanged

#### **Task Model:**
```python
class Task(BaseModel):
    id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime
```

**Purpose:** Represents the complete task object returned by the API

**Fields:**
- `id` - Auto-generated unique identifier
- `title`, `status`, `priority` - User-provided data
- `created_at` - Timestamp when task was created
- `updated_at` - Timestamp when task was last modified

---

### 2. **storage.py** - In-Memory Data Storage

This file simulates a database using a Python dictionary.

#### **The TaskStorage Class:**

```python
class TaskStorage:
    def __init__(self):
        self.tasks: Dict[int, dict] = {}
        self.next_id: int = 1
```

**Data Structure:**
- `tasks` - Dictionary storing tasks: `{1: task1_dict, 2: task2_dict, ...}`
- `next_id` - Counter for generating unique IDs (auto-increment)

#### **Methods Explained:**

##### **create_task(task_data: TaskCreate) -> Task**

```python
def create_task(self, task_data: TaskCreate) -> Task:
    task_id = self.next_id
    self.next_id += 1
    
    now = datetime.now()
    
    task_dict = {
        "id": task_id,
        "title": task_data.title,
        "status": task_data.status,
        "priority": task_data.priority,
        "created_at": now,
        "updated_at": now,
    }
    
    self.tasks[task_id] = task_dict
    return Task(**task_dict)
```

**Flow:**
1. Generate new ID from counter
2. Increment counter for next task
3. Create timestamp
4. Build complete task dictionary with all fields
5. Store in dictionary
6. Return as Pydantic Task model

##### **get_task(task_id: int) -> Optional[Task]**

```python
def get_task(self, task_id: int) -> Optional[Task]:
    task_dict = self.tasks.get(task_id)
    if task_dict:
        return Task(**task_dict)
    return None
```

**Flow:**
1. Look up task by ID in dictionary
2. If found, convert to Task model and return
3. If not found, return None

##### **get_all_tasks(...) -> List[Task]**

```python
def get_all_tasks(
    self,
    status_filter: Optional[TaskStatus] = None,
    priority_filter: Optional[TaskPriority] = None,
    sort_by: str = "created_at",
    sort_desc: bool = False
) -> List[Task]:
    tasks = list(self.tasks.values())
    
    if status_filter:
        tasks = [t for t in tasks if t["status"] == status_filter]
    
    if priority_filter:
        tasks = [t for t in tasks if t["priority"] == priority_filter]
    
    if sort_by == "priority":
        priority_order = {"high": 3, "medium": 2, "low": 1}
        tasks.sort(
            key=lambda t: priority_order.get(t["priority"], 0),
            reverse=sort_desc
        )
    else:
        tasks.sort(
            key=lambda t: t.get(sort_by, ""),
            reverse=sort_desc
        )
    
    return [Task(**t) for t in tasks]
```

**Flow:**
1. Start with all tasks as a list
2. Apply status filter if provided (list comprehension)
3. Apply priority filter if provided (list comprehension)
4. Sort by requested field:
   - For priority: Map strings to numbers (high=3, medium=2, low=1) for semantic sorting
   - For other fields: Sort directly by field value
5. Apply sort direction (ascending or descending)
6. Convert all dictionaries to Task models

**Why the priority mapping?**
Without it, priorities would sort alphabetically:
- Alphabetical: "done" < "high" < "low" < "medium" ❌
- Semantic: high > medium > low ✅

##### **update_task(task_id: int, task_update: TaskUpdate) -> Optional[Task]**

```python
def update_task(self, task_id: int, task_update: TaskUpdate) -> Optional[Task]:
    task_dict = self.tasks.get(task_id)
    if not task_dict:
        return None
    
    if task_update.title is not None:
        task_dict["title"] = task_update.title
    if task_update.status is not None:
        task_dict["status"] = task_update.status
    if task_update.priority is not None:
        task_dict["priority"] = task_update.priority
    
    task_dict["updated_at"] = datetime.now()
    
    return Task(**task_dict)
```

**Flow:**
1. Look up task by ID
2. Return None if not found
3. Update only fields that are provided (not None)
4. Always update the `updated_at` timestamp
5. Return updated task

**Key concept:** Partial updates - only provided fields are changed

##### **delete_task(task_id: int) -> bool**

```python
def delete_task(self, task_id: int) -> bool:
    if task_id in self.tasks:
        del self.tasks[task_id]
        return True
    return False
```

**Flow:**
1. Check if task exists
2. If yes, delete from dictionary and return True
3. If no, return False

#### **Singleton Instance:**

```python
task_storage = TaskStorage()
```

Creates a single global instance used throughout the application.

---

### 3. **main.py** - FastAPI Application

This file defines the REST API endpoints.

#### **App Initialization:**

```python
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(
    title="Mini Task Management API",
    description="A simple REST API for managing tasks",
    version="1.0.0"
)
```

Creates the FastAPI application with metadata used in auto-generated docs.

#### **Endpoints Explained:**

##### **POST /tasks - Create Task**

```python
@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate):
    task = task_storage.create_task(task_data)
    return task
```

**Decorator breakdown:**
- `@app.post("/tasks")` - Handle POST requests at /tasks endpoint
- `response_model=Task` - Response will be validated against Task model
- `status_code=201` - Return 201 Created on success

**Parameters:**
- `task_data: TaskCreate` - FastAPI automatically:
  - Reads JSON from request body
  - Validates against TaskCreate model
  - Returns 422 if validation fails
  - Injects validated object into function

**Flow:**
1. Receive JSON request body
2. Pydantic validates it
3. Call storage to create task
4. Return task with 201 status

##### **GET /tasks - List Tasks**

```python
@app.get("/tasks", response_model=list[Task])
def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_desc: bool = Query(False, description="Sort in descending order if true")
):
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
```

**Query Parameters:**
- `status` - Optional filter (validates against TaskStatus Literal)
- `priority` - Optional filter (validates against TaskPriority Literal)
- `sort_by` - Field to sort by (default: created_at)
- `sort_desc` - Sort direction (default: False = ascending)

**Validation:**
- Whitelist allowed sort fields for security
- Reject invalid field names with 422 error
- Prevents potential issues from arbitrary field access

**Examples:**
- `/tasks` - All tasks
- `/tasks?status=todo` - Only todo tasks
- `/tasks?priority=high&sort_by=title` - High priority tasks sorted by title

##### **GET /tasks/{task_id} - Get Single Task**

```python
@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    task = task_storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Path Parameter:**
- `{task_id}` - Captured from URL and converted to int
- Example: `/tasks/5` → task_id=5

**Error Handling:**
- If task not found, raise HTTPException with 404 status
- FastAPI converts this to proper HTTP response

##### **PUT /tasks/{task_id} - Update Task**

```python
@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_update: TaskUpdate):
    task = task_storage.update_task(task_id, task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Parameters:**
- `task_id` - From URL path
- `task_update` - From request body, validated against TaskUpdate model

**Partial Update Example:**
```json
PUT /tasks/1
Body: {"status": "done"}
```
Only updates status, title and priority remain unchanged.

##### **DELETE /tasks/{task_id} - Delete Task**

```python
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    deleted = task_storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return None
```

**Status Code 204:**
- Means "No Content"
- Success but no response body
- REST convention for successful deletion

##### **GET / - Root Endpoint**

```python
@app.get("/")
def root():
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
```

**Purpose:** Provides API information at root URL

---

### 4. **test_api.py** - Test Suite

This file contains comprehensive tests for all API functionality.

#### **Setup:**

```python
from fastapi.testclient import TestClient
from main import app
from storage import task_storage

client = TestClient(app)
```

**TestClient:**
- Simulates HTTP requests without starting a real server
- Synchronous, perfect for testing
- Returns Response objects like a real HTTP client

#### **Reset Fixture:**

```python
@pytest.fixture(autouse=True)
def reset_storage():
    task_storage.tasks = {}
    task_storage.next_id = 1
```

**Purpose:**
- Runs before every test (`autouse=True`)
- Clears storage to empty state
- Ensures tests don't interfere with each other
- Each test starts with clean slate

#### **Test Categories:**

##### **1. Basic CRUD Operations:**

```python
def test_create_task():
    response = client.post(
        "/tasks",
        json={"title": "Test Task", "status": "todo", "priority": "high"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["status"] == "todo"
    assert data["priority"] == "high"
    assert data["id"] == 1
```

Tests that tasks can be created successfully with correct status code and data.

##### **2. Validation Tests:**

```python
def test_create_task_empty_title():
    response = client.post(
        "/tasks",
        json={"title": ""}
    )
    assert response.status_code == 422
```

Tests that invalid input is rejected with 422 status code.

##### **3. Filtering Tests:**

```python
def test_list_tasks_filter_by_status():
    client.post("/tasks", json={"title": "Todo Task", "status": "todo"})
    client.post("/tasks", json={"title": "Done Task", "status": "done"})
    
    response = client.get("/tasks?status=todo")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Todo Task"
```

Tests that filtering returns only matching tasks.

##### **4. Sorting Tests:**

```python
def test_list_tasks_sort_by_title():
    client.post("/tasks", json={"title": "Zebra"})
    client.post("/tasks", json={"title": "Apple"})
    
    response = client.get("/tasks?sort_by=title")
    data = response.json()
    assert data[0]["title"] == "Apple"
    assert data[1]["title"] == "Zebra"
```

Tests that sorting orders tasks correctly.

##### **5. Error Cases:**

```python
def test_get_task_not_found():
    response = client.get("/tasks/999")
    assert response.status_code == 404
```

Tests that non-existent resources return 404.

##### **6. Complete Workflow:**

```python
def test_full_workflow():
    # Create
    create_response = client.post("/tasks", json={"title": "Workflow Task"})
    task_id = create_response.json()["id"]
    
    # Update
    client.put(f"/tasks/{task_id}", json={"status": "done"})
    
    # Verify
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.json()["status"] == "done"
    
    # Delete
    client.delete(f"/tasks/{task_id}")
    
    # Verify deletion
    final_response = client.get(f"/tasks/{task_id}")
    assert final_response.status_code == 404
```

Tests a complete lifecycle from creation to deletion.

---

## 🔧 How Everything Works Together

### Request Flow Example (Creating a Task):

1. **Client sends request:**
   ```
   POST /tasks
   {"title": "Buy groceries", "priority": "high"}
   ```

2. **FastAPI receives request** (main.py):
   - Routes to `create_task()` function
   - Extracts JSON body

3. **Pydantic validates** (models.py):
   - Validates against `TaskCreate` model
   - Checks title is non-empty
   - Sets default status="todo" if not provided
   - Runs custom validator to strip whitespace
   - Returns 422 if validation fails

4. **Storage creates task** (storage.py):
   - Generates new ID
   - Creates timestamp
   - Builds task dictionary
   - Stores in memory
   - Returns Task object

5. **FastAPI returns response:**
   - Converts Task model to JSON
   - Returns with 201 status code

6. **Client receives:**
   ```json
   {
     "id": 1,
     "title": "Buy groceries",
     "status": "todo",
     "priority": "high",
     "created_at": "2026-07-24T10:30:00",
     "updated_at": "2026-07-24T10:30:00"
   }
   ```

---

## 🎯 Key Concepts

### 1. **Separation of Concerns:**
- **models.py** - What data looks like (structure + validation)
- **storage.py** - How data is stored and retrieved (persistence)
- **main.py** - How clients interact with data (HTTP API)

### 2. **Pydantic Validation:**
- Automatic type validation
- Custom validators for complex rules
- Clear error messages
- No manual validation code needed

### 3. **REST Conventions:**
- POST for creation (201 Created)
- GET for reading (200 OK)
- PUT for updating (200 OK)
- DELETE for deletion (204 No Content)
- 404 for not found
- 422 for validation errors

### 4. **Partial Updates:**
- PUT endpoint accepts partial data
- Only provided fields are updated
- Others remain unchanged
- Flexible and convenient

### 5. **Type Safety:**
- Literal types restrict values
- IDE catches errors early
- Runtime validation via Pydantic
- Self-documenting code

---

## 🚀 Running the Application

### Start Server:
```bash
uvicorn main:app --reload
```

### Run Tests:
```bash
pytest test_api.py -v
```

### Access API:
- Main endpoint: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

---

## 📚 Technology Stack

- **FastAPI** - Modern web framework for building APIs
- **Pydantic** - Data validation using Python type hints
- **Uvicorn** - ASGI server for running FastAPI
- **Pytest** - Testing framework
- **httpx** - HTTP client for testing (via TestClient)

---

## 🔄 Extending the Application

### Adding a Database:
Replace `storage.py` with:
- SQLAlchemy ORM
- Database connection (PostgreSQL, MySQL, etc.)
- Same interface, different implementation

### Adding Authentication:
- Use FastAPI security utilities
- Add JWT token validation
- Add user ownership to tasks

### Adding Pagination:
- Add `skip` and `limit` parameters to list endpoint
- Slice results: `tasks[skip:skip+limit]`
- Return pagination metadata

### Adding Search:
- Add search query parameter
- Filter by title containing keyword
- Use database full-text search for better performance

---

This comprehensive explanation covers all files, code, and concepts in the Mini Task Management API project.
