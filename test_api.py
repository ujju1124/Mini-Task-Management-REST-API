"""
Basic tests for the Task Management API.
These tests verify that create, list, get, update, and delete operations work correctly.
"""

import pytest
from fastapi.testclient import TestClient
from main import app
from storage import task_storage


# Create a test client
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_storage():
    """Reset the storage before each test so tests don't interfere with each other"""
    task_storage.tasks = {}
    task_storage.next_id = 1


def test_create_task():
    """Test creating a new task"""
    response = client.post(
        "/tasks",
        json={"title": "Test Task", "status": "todo", "priority": "high"}
    )
    assert response.status_code == 201  # Created
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["status"] == "todo"
    assert data["priority"] == "high"
    assert data["id"] == 1
    assert "created_at" in data
    assert "updated_at" in data


def test_create_task_with_defaults():
    """Test creating a task with only required fields (title)"""
    response = client.post(
        "/tasks",
        json={"title": "Minimal Task"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Minimal Task"
    assert data["status"] == "todo"  # Default value
    assert data["priority"] == "medium"  # Default value


def test_create_task_empty_title():
    """Test that creating a task with empty title fails"""
    response = client.post(
        "/tasks",
        json={"title": ""}
    )
    assert response.status_code == 422  # Validation error


def test_create_task_whitespace_title():
    """Test that creating a task with only whitespace title fails"""
    response = client.post(
        "/tasks",
        json={"title": "   "}
    )
    assert response.status_code == 422  # Validation error


def test_list_tasks():
    """Test listing all tasks"""
    # Create some tasks first
    client.post("/tasks", json={"title": "Task 1"})
    client.post("/tasks", json={"title": "Task 2"})
    client.post("/tasks", json={"title": "Task 3"})
    
    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"
    assert data[2]["title"] == "Task 3"


def test_list_tasks_empty():
    """Test listing tasks when there are none"""
    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.json()
    assert data == []


def test_list_tasks_filter_by_status():
    """Test filtering tasks by status"""
    client.post("/tasks", json={"title": "Todo Task", "status": "todo"})
    client.post("/tasks", json={"title": "In Progress Task", "status": "in_progress"})
    client.post("/tasks", json={"title": "Done Task", "status": "done"})
    
    response = client.get("/tasks?status=todo")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Todo Task"


def test_list_tasks_filter_by_priority():
    """Test filtering tasks by priority"""
    client.post("/tasks", json={"title": "Low Priority", "priority": "low"})
    client.post("/tasks", json={"title": "High Priority", "priority": "high"})
    
    response = client.get("/tasks?priority=high")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "High Priority"


def test_list_tasks_sort_by_title():
    """Test sorting tasks by title"""
    client.post("/tasks", json={"title": "Zebra"})
    client.post("/tasks", json={"title": "Apple"})
    client.post("/tasks", json={"title": "Mango"})
    
    response = client.get("/tasks?sort_by=title")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["title"] == "Apple"
    assert data[1]["title"] == "Mango"
    assert data[2]["title"] == "Zebra"


def test_list_tasks_sort_descending():
    """Test sorting tasks in descending order"""
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second"})
    
    response = client.get("/tasks?sort_by=title&sort_desc=true")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["title"] == "Second"
    assert data[1]["title"] == "First"


def test_get_task():
    """Test getting a single task by ID"""
    create_response = client.post("/tasks", json={"title": "Get Me"})
    task_id = create_response.json()["id"]
    
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Get Me"


def test_get_task_not_found():
    """Test getting a task that doesn't exist"""
    response = client.get("/tasks/999")
    assert response.status_code == 404


def test_update_task():
    """Test updating a task"""
    create_response = client.post("/tasks", json={"title": "Original"})
    task_id = create_response.json()["id"]
    
    response = client.put(
        f"/tasks/{task_id}",
        json={"title": "Updated", "status": "done"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"
    assert data["status"] == "done"
    assert data["priority"] == "medium"  # Should remain unchanged


def test_update_task_partial():
    """Test partial update (only updating one field)"""
    create_response = client.post(
        "/tasks",
        json={"title": "Original", "priority": "low"}
    )
    task_id = create_response.json()["id"]
    
    # Only update status
    response = client.put(
        f"/tasks/{task_id}",
        json={"status": "in_progress"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Original"  # Unchanged
    assert data["status"] == "in_progress"  # Updated
    assert data["priority"] == "low"  # Unchanged


def test_update_task_not_found():
    """Test updating a task that doesn't exist"""
    response = client.put(
        "/tasks/999",
        json={"title": "Updated"}
    )
    assert response.status_code == 404


def test_update_task_empty_title():
    """Test that updating with empty title fails"""
    create_response = client.post("/tasks", json={"title": "Original"})
    task_id = create_response.json()["id"]
    
    response = client.put(
        f"/tasks/{task_id}",
        json={"title": ""}
    )
    assert response.status_code == 422  # Validation error


def test_delete_task():
    """Test deleting a task"""
    create_response = client.post("/tasks", json={"title": "Delete Me"})
    task_id = create_response.json()["id"]
    
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204  # No content
    
    # Verify it's actually deleted
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_task_not_found():
    """Test deleting a task that doesn't exist"""
    response = client.delete("/tasks/999")
    assert response.status_code == 404


def test_full_workflow():
    """Test a complete workflow: create, list, update, get, delete"""
    # Create
    create_response = client.post(
        "/tasks",
        json={"title": "Workflow Task", "priority": "high"}
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]
    
    # List
    list_response = client.get("/tasks")
    assert len(list_response.json()) == 1
    
    # Update
    update_response = client.put(
        f"/tasks/{task_id}",
        json={"status": "done"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "done"
    
    # Get
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 200
    assert get_response.json()["status"] == "done"
    
    # Delete
    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204
    
    # Verify empty
    final_list = client.get("/tasks")
    assert len(final_list.json()) == 0
