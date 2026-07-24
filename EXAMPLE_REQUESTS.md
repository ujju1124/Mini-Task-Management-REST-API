# Example API Requests

This file contains ready-to-use examples for testing the API. Start the server first with:
```bash
uvicorn main:app --reload
```

Then open another terminal and run these commands:

---

## 1. Create Tasks

**Create a high-priority task:**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Buy groceries\", \"priority\": \"high\"}"
```

**Create a task with all fields:**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Write report\", \"status\": \"in_progress\", \"priority\": \"medium\"}"
```

**Create a minimal task (only title):**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Review code\"}"
```

**Create more tasks for testing:**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Fix bug #123\", \"status\": \"todo\", \"priority\": \"high\"}"
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Update documentation\", \"status\": \"done\", \"priority\": \"low\"}"
```

---

## 2. List Tasks

**Get all tasks:**
```bash
curl http://localhost:8000/tasks
```

**Filter by status (todo):**
```bash
curl http://localhost:8000/tasks?status=todo
```

**Filter by status (in_progress):**
```bash
curl http://localhost:8000/tasks?status=in_progress
```

**Filter by status (done):**
```bash
curl http://localhost:8000/tasks?status=done
```

**Filter by priority (high):**
```bash
curl http://localhost:8000/tasks?priority=high
```

**Filter by priority (low):**
```bash
curl http://localhost:8000/tasks?priority=low
```

**Combine filters (high priority todo items):**
```bash
curl http://localhost:8000/tasks?status=todo&priority=high
```

---

## 3. Sort Tasks

**Sort by title (ascending):**
```bash
curl http://localhost:8000/tasks?sort_by=title
```

**Sort by title (descending):**
```bash
curl "http://localhost:8000/tasks?sort_by=title&sort_desc=true"
```

**Sort by priority (high to low):**
```bash
curl "http://localhost:8000/tasks?sort_by=priority&sort_desc=true"
```

**Sort by created_at (newest first):**
```bash
curl "http://localhost:8000/tasks?sort_by=created_at&sort_desc=true"
```

**Sort by status:**
```bash
curl http://localhost:8000/tasks?sort_by=status
```

---

## 4. Get Single Task

**Get task with ID 1:**
```bash
curl http://localhost:8000/tasks/1
```

**Get task with ID 2:**
```bash
curl http://localhost:8000/tasks/2
```

**Try to get non-existent task (should return 404):**
```bash
curl http://localhost:8000/tasks/999
```

---

## 5. Update Tasks

**Update task status to done:**
```bash
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"status\": \"done\"}"
```

**Update task priority:**
```bash
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"priority\": \"low\"}"
```

**Update task title:**
```bash
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"title\": \"Buy groceries - UPDATED\"}"
```

**Update multiple fields at once:**
```bash
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"title\": \"Completed groceries\", \"status\": \"done\", \"priority\": \"low\"}"
```

**Try to update non-existent task (should return 404):**
```bash
curl -X PUT http://localhost:8000/tasks/999 -H "Content-Type: application/json" -d "{\"status\": \"done\"}"
```

---

## 6. Delete Tasks

**Delete task with ID 1:**
```bash
curl -X DELETE http://localhost:8000/tasks/1
```

**Delete task with ID 2:**
```bash
curl -X DELETE http://localhost:8000/tasks/2
```

**Try to delete non-existent task (should return 404):**
```bash
curl -X DELETE http://localhost:8000/tasks/999
```

---

## 7. Test Validation Errors

**Try to create task with empty title (should return 422):**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"\"}"
```

**Try to create task with only whitespace title (should return 422):**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"   \"}"
```

**Try to create task with invalid status (should return 422):**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Test\", \"status\": \"invalid_status\"}"
```

**Try to create task with invalid priority (should return 422):**
```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Test\", \"priority\": \"super_high\"}"
```

---

## 8. Full Workflow Example

Run these commands in sequence to see a complete workflow:

```bash
# 1. Create a task
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Complete project\", \"priority\": \"high\"}"

# 2. List all tasks
curl http://localhost:8000/tasks

# 3. Get the specific task (assume ID is 1)
curl http://localhost:8000/tasks/1

# 4. Update status to in_progress
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"status\": \"in_progress\"}"

# 5. Get the task again to see changes
curl http://localhost:8000/tasks/1

# 6. Complete the task
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d "{\"status\": \"done\"}"

# 7. Delete the task
curl -X DELETE http://localhost:8000/tasks/1

# 8. Try to get deleted task (should return 404)
curl http://localhost:8000/tasks/1
```

---

## Tips for Testing

1. **Pretty print JSON responses** - Pipe curl output through `jq` if you have it installed:
   ```bash
   curl http://localhost:8000/tasks | jq
   ```

2. **Include verbose output** - Add `-v` flag to see headers and status codes:
   ```bash
   curl -v http://localhost:8000/tasks/1
   ```

3. **Save response to file:**
   ```bash
   curl http://localhost:8000/tasks > tasks.json
   ```

4. **Use the interactive API docs** - Visit http://localhost:8000/docs for a web interface where you can test all endpoints without curl

5. **Check response codes:**
   - 201 = Created successfully
   - 200 = Success (GET/PUT)
   - 204 = Success with no content (DELETE)
   - 404 = Not found
   - 422 = Validation error
