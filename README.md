# Mini Task Management REST API

A simple REST API for managing tasks, built with FastAPI and in-memory storage.

## Features

- Create, read, update, and delete tasks
- Filter tasks by status and priority
- Sort tasks by any field
- Input validation with proper error messages
- RESTful design with correct HTTP status codes
- 19 comprehensive tests

## Quick Start

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/ujju1124/Mini-Task-Management-REST-API.git
   cd Mini-Task-Management-REST-API
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the API

Start the server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

Interactive documentation: `http://localhost:8000/docs`

### Running Tests

```bash
pytest test_api.py -v
```

## Project Structure

```
Mini-Task-Management-REST-API/
├── main.py              # FastAPI application
├── models.py            # Pydantic models
├── storage.py           # In-memory storage
├── test_api.py          # Test suite
├── requirements.txt     # Dependencies
├── README.md           # Documentation
└── LICENSE             # MIT License
```

## API Endpoints

### Create Task
```
POST /tasks
Body: {"title": "Task name", "status": "todo", "priority": "medium"}
Returns: 201 Created
```

### List Tasks
```
GET /tasks?status=todo&priority=high&sort_by=created_at&sort_desc=false
Returns: 200 OK
```

### Get Task
```
GET /tasks/{id}
Returns: 200 OK or 404 Not Found
```

### Update Task
```
PUT /tasks/{id}
Body: {"status": "done"}
Returns: 200 OK or 404 Not Found
```

### Delete Task
```
DELETE /tasks/{id}
Returns: 204 No Content or 404 Not Found
```

## Task Model

Each task has:
- `id` - Unique identifier (auto-generated)
- `title` - Task title (required, non-empty)
- `status` - todo, in_progress, or done (default: todo)
- `priority` - low, medium, or high (default: medium)
- `created_at` - Creation timestamp (auto-generated)
- `updated_at` - Last update timestamp (auto-generated)

## Design Decisions and Assumptions

### In-Memory Storage
- Used a Python dictionary for simplicity and focus on API design
- Easy to understand and test
- In production, this would be replaced with a database (PostgreSQL, MongoDB, etc.)
- The storage layer is separate, making it easy to swap implementations

### Pydantic Models
- Used Pydantic's `Literal` type instead of Enum for status and priority
- Provides automatic validation with clear error messages
- Three separate models: TaskCreate (for creation), TaskUpdate (for updates), Task (for responses)
- This separation makes the API contract clear and explicit

### Partial Updates
- PUT endpoint supports partial updates - only send fields you want to change
- Used a separate TaskUpdate model where all fields are optional
- More flexible than requiring all fields to be sent

### Validation
- Title cannot be empty or only whitespace
- Status must be one of: todo, in_progress, done
- Priority must be one of: low, medium, high
- All validation happens automatically via Pydantic
- Invalid requests return 422 status code with descriptive error messages

### HTTP Status Codes
Follows REST conventions:
- `201 Created` - Successfully created a new resource
- `200 OK` - Successfully retrieved or updated a resource
- `204 No Content` - Successfully deleted a resource (no response body)
- `404 Not Found` - Requested resource doesn't exist
- `422 Unprocessable Entity` - Validation failed

### Sorting
- Priority sorting uses a mapping (high=3, medium=2, low=1) to ensure semantic ordering
- Without this, alphabetical sorting would give incorrect priority order
- All other fields sort naturally

### Testing
- Each test resets storage to ensure isolation
- Tests cover all CRUD operations, validation, filtering, and edge cases
- 19 comprehensive tests ensure API reliability

### API Design Choices
- RESTful URL structure (/tasks, /tasks/{id})
- Consistent use of HTTP methods (GET, POST, PUT, DELETE)
- Query parameters for filtering and sorting
- JSON request/response format
- Auto-generated interactive documentation via FastAPI

## License

MIT License - see [LICENSE](LICENSE) file for details.
