# Changes: Using Pydantic Literal Instead of Enum

## What Changed?

We replaced Python's `Enum` class with Pydantic's `Literal` type for defining allowed values for `status` and `priority` fields.

---

## Before (Using Enum):

```python
from enum import Enum

class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

# Usage in model
status: Optional[TaskStatus] = TaskStatus.TODO
```

---

## After (Using Pydantic Literal):

```python
from typing import Literal

TaskStatus = Literal["todo", "in_progress", "done"]
TaskPriority = Literal["low", "medium", "high"]

# Usage in model
status: Optional[TaskStatus] = "todo"
```

---

## Why This Change is Better?

### 1. **More Pydantic-Native** ✅
`Literal` is from Python's `typing` module and integrates seamlessly with Pydantic. It's the recommended approach in Pydantic v2 documentation.

### 2. **Simpler and Cleaner** ✅
```python
# Enum - verbose
status: Optional[TaskStatus] = TaskStatus.TODO

# Literal - simple
status: Optional[TaskStatus] = "todo"
```

No need to reference `TaskStatus.TODO`, just use the string directly!

### 3. **No Special Configuration Needed** ✅
With Enum, we needed:
```python
model_config = ConfigDict(use_enum_values=True)
```

With Literal, this is not needed - it just works!

### 4. **Better Type Hints in IDEs** ✅
IDEs like VS Code will show:
```
status: Literal["todo", "in_progress", "done"]
```

This is clearer than seeing `TaskStatus` and having to jump to the definition.

### 5. **Same Validation** ✅
Both approaches validate that only allowed values are accepted:
```python
# ✅ Valid
{"status": "todo"}

# ❌ Invalid - 422 error
{"status": "invalid_status"}
```

### 6. **JSON Schema is Cleaner** ✅
In the Swagger UI (`/docs`), Literal produces:
```json
{
  "status": {
    "type": "string",
    "enum": ["todo", "in_progress", "done"]
  }
}
```

It's more straightforward than Enum's complex schema.

---

## What Stayed the Same?

✅ **All tests pass** (19/19)  
✅ **API behavior is identical**  
✅ **Validation works the same**  
✅ **Swagger docs work the same**  
✅ **HTTP responses are unchanged**  

---

## Technical Details

### Type Definition:
```python
# Literal creates a type that only accepts these exact values
TaskStatus = Literal["todo", "in_progress", "done"]

# This means:
valid_status: TaskStatus = "todo"           # ✅ OK
invalid_status: TaskStatus = "completed"    # ❌ Type error
```

### Using in Pydantic Models:
```python
class TaskCreate(BaseModel):
    status: Optional[TaskStatus] = "todo"  # Simple string default
```

### Validation:
Pydantic automatically validates that the value is one of the allowed strings. If not, it raises a `ValidationError` which FastAPI converts to a 422 response.

---

## Why Not Use Plain Strings?

You might ask: "Why not just use `str`?"

```python
# Bad - no validation
status: str = "todo"
# User could send: "invalid_status" ❌

# Good - validates allowed values
status: TaskStatus = "todo"
# User can only send: "todo", "in_progress", or "done" ✅
```

`Literal` gives you:
- **Type safety** - IDE catches errors before runtime
- **Auto-validation** - Pydantic rejects invalid values
- **Auto-documentation** - Swagger shows allowed values
- **Self-documenting code** - Clear what values are valid

---

## When to Use Enum vs Literal?

### Use `Literal` when:
✅ You have a small set of string values (like our status/priority)  
✅ You're using Pydantic models  
✅ You want simple, clean code  
✅ You want better IDE support  

### Use `Enum` when:
- You need methods on your enum values
- You want to iterate over all possible values
- You're not using Pydantic
- You have complex enum logic

---

## Example in Action

### Creating a Task:
```python
# Both work the same:
task = TaskCreate(title="Test", status="todo")  # ✅ Valid
task = TaskCreate(title="Test", status="xyz")   # ❌ ValidationError
```

### In the API:
```bash
# Valid request
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "status": "todo"}'
# Response: 201 Created ✅

# Invalid request
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "status": "invalid"}'
# Response: 422 Unprocessable Entity ❌
```

---

## Summary

**The change from Enum to Literal:**
- ✅ Makes code cleaner and more Pydantic-native
- ✅ Simplifies default values (use strings directly)
- ✅ Removes need for special configuration
- ✅ Improves IDE type hints
- ✅ Maintains all validation and functionality
- ✅ All tests still pass

**This is a better approach for Pydantic-based FastAPI projects!** 🚀

---

## References

- [Pydantic Literal Types](https://docs.pydantic.dev/latest/api/types/#pydantic.types.Literal)
- [Python typing.Literal](https://docs.python.org/3/library/typing.html#typing.Literal)
- [FastAPI Type Hints](https://fastapi.tiangolo.com/python-types/)
