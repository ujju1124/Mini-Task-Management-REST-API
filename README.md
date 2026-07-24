# Mini Task Management REST API

A clean, simple REST API for managing tasks, built with FastAPI and in-memory storage. Perfect for learning REST API design patterns and FastAPI fundamentals.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.139+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ Features

- ✅ **Full CRUD Operations** - Create, read, update, and delete tasks
- 🔍 **Filtering** - Filter tasks by status and priority
- 📊 **Sorting** - Sort tasks by any field (ascending or descending)
- ✨ **Input Validation** - Automatic validation with clear error messages
- 📚 **Auto-Generated Docs** - Interactive API documentation via Swagger UI
- 🧪 **Comprehensive Tests** - 19 tests covering all functionality
- 🚀 **RESTful Design** - Proper HTTP methods and status codes

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ujju1124/Mini-Task-Management-REST-API.git
   cd Mini-Task-Management-REST-API
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the API

**Start the server:**
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### 📖 Interactive Documentation

FastAPI provides automatic interactive documentation:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

You can test all endpoints directly from the Swagger UI interface!

### 🧪 Running Tests

**Run all tests:**
```bash
pytest test_api.py -v
```

**Expected output:**
```
19 passed ✅
```

## 📁 Project Structure

```
Mini-Task-Management-REST-API/
├── main.py                # FastAPI app and all API endpoints
├── models.py              # Pydantic models for data validation
├── storage.py             # In-memory storage (task CRUD operations)
├── test_api.py            # Comprehensive test suite
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── CODE_EXPLANATION.md   # Detailed code walkthrough
├── CHANGES.md            # Enum to Literal change explanation
└── EXAMPLE_REQUESTS.md   # Ready-to-use API examples
```

### File Explanations

**`models.py`** - Defines the data structures:
- `TaskStatus` and `TaskPriority` use Pydantic's `Literal` type to limit valid values
- `TaskCreate` model validates data when creating tasks
- `TaskUpdate` model validates partial updates
- `Task` model represents the complete task with all fields
- Uses Pydantic for automatic validation (rejects empty titles, invalid statuses, etc.)

**`storage.py`** - Handles all data operations:
- `TaskStorage` class manages a dictionary of tasks in memory
- Provides methods for create, read, update, delete operations
- Implements filtering and sorting logic
- Uses a simple counter (`next_id`) to generate unique task IDs

**`main.py`** - The FastAPI application:
- Defines all five REST endpoints (POST, GET, GET by ID, PUT, DELETE)
- Handles HTTP requests and returns appropriate status codes
- Validates query parameters for filtering and sorting
- Raises HTTP exceptions for errors (404 Not Found, 422 Validation Error)

**`test_api.py`** - Comprehensive test suite:
- Tests all CRUD operations
- Verifies validation rules (empty titles, invalid values)
- Tests filtering, sorting, and edge cases
- Uses pytest fixtures to reset storage between tests

For a detailed code explanation, see [CODE_EXPLANATION.md](CODE_EXPLANATION.md).

## 📡 API Endpoints

### Create Task
```http
POST /tasks
Content-Type: application/json

{
  "title": "Task name",
  "status": "todo",
  "priority": "medium"
}
```
**Response:** `201 Created`

### List Tasks
```http
GET /tasks?status=todo&priority=high&sort_by=created_at&sort_desc=false
```
**Response:** `200 OK` with array of tasks

### Get Task
```http
GET /tasks/{id}
```
**Response:** `200 OK` with task, or `404 Not Found`

### Update Task
```http
PUT /tasks/{id}
Content-Type: application/json

{
  "status": "done"
}
```
**Response:** `200 OK` with updated task, or `404 Not Found`

*Note: Partial updates supported - only send fields to change*

### Delete Task
```http
DELETE /tasks/{id}
```
**Response:** `204 No Content`, or `404 Not Found`

## 💡 Design Decisions

### Why In-Memory Storage?
Uses a Python dictionary to keep the code simple and focused on API design. In production, replace `storage.py` with a database layer (SQLAlchemy with PostgreSQL) - the API endpoints won't need to change.

### Why Partial Updates?
The `PUT /tasks/{id}` endpoint allows partial updates - you only send the fields you want to change. More flexible than requiring all fields. Uses a separate `TaskUpdate` model where all fields are optional.

### Why Pydantic Literal Instead of Enum?
`Literal` is more Pydantic-native, simpler, and provides the same validation benefits. See [CHANGES.md](CHANGES.md) for detailed explanation.

### HTTP Status Codes
Follows REST conventions:
- `201 Created` - New resource created
- `200 OK` - Successful read or update
- `204 No Content` - Successful deletion (no body returned)
- `404 Not Found` - Resource doesn't exist
- `422 Unprocessable Entity` - Validation failed

## 🧪 Example Usage

**Create a task:**
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write documentation", "priority": "high"}'
```

**List all high-priority tasks:**
```bash
curl "http://localhost:8000/tasks?priority=high"
```

**Update task status:**
```bash
curl -X PUT http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}'
```

**Delete a task:**
```bash
curl -X DELETE http://localhost:8000/tasks/1
```

For more examples, see [EXAMPLE_REQUESTS.md](EXAMPLE_REQUESTS.md).

## 🔮 Future Enhancements

Potential improvements for production use:
- [ ] Add PostgreSQL database with SQLAlchemy
- [ ] Implement authentication (JWT tokens)
- [ ] Add user ownership of tasks
- [ ] Implement pagination for large lists
- [ ] Add task due dates and reminders
- [ ] Add task tags/categories
- [ ] Implement task search functionality
- [ ] Add Docker containerization
- [ ] Add CI/CD pipeline

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/ujju1124/Mini-Task-Management-REST-API/issues).

## 👤 Author

**Ujwal**
- GitHub: [@ujju1124](https://github.com/ujju1124)
- Repository: [Mini-Task-Management-REST-API](https://github.com/ujju1124/Mini-Task-Management-REST-API)

## 🌟 Show Your Support

Give a ⭐️ if this project helped you learn FastAPI or REST API design!

---

Built with ❤️ using FastAPI
