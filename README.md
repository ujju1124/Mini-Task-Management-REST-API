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

## License

MIT License - see [LICENSE](LICENSE) file for details.
