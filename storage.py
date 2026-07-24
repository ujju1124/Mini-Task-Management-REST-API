"""
In-memory storage for tasks.
We use a simple dictionary to store tasks and a counter for generating IDs.
In a real app, this would be a database.
"""

from datetime import datetime
from typing import Dict, List, Optional
from models import Task, TaskCreate, TaskUpdate, TaskStatus, TaskPriority


class TaskStorage:
    """Handles all task CRUD operations in memory"""
    
    def __init__(self):
        # Dictionary to store tasks: {id: task_dict}
        self.tasks: Dict[int, dict] = {}
        # Counter to generate unique IDs (starts at 1)
        self.next_id: int = 1
    
    def create_task(self, task_data: TaskCreate) -> Task:
        """Create and store a new task"""
        task_id = self.next_id
        self.next_id += 1  # Increment for next task
        
        now = datetime.now()
        
        # Build the complete task dictionary
        task_dict = {
            "id": task_id,
            "title": task_data.title,
            "status": task_data.status,
            "priority": task_data.priority,
            "created_at": now,
            "updated_at": now,
        }
        
        # Store it
        self.tasks[task_id] = task_dict
        
        # Return as a Task model (for validation and consistency)
        return Task(**task_dict)
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a single task by ID, or None if not found"""
        task_dict = self.tasks.get(task_id)
        if task_dict:
            return Task(**task_dict)
        return None
    
    def get_all_tasks(
        self,
        status_filter: Optional[TaskStatus] = None,
        priority_filter: Optional[TaskPriority] = None,
        sort_by: str = "created_at",
        sort_desc: bool = False
    ) -> List[Task]:
        """
        Get all tasks with optional filtering and sorting.
        
        Args:
            status_filter: Only return tasks with this status
            priority_filter: Only return tasks with this priority
            sort_by: Field name to sort by
            sort_desc: If True, sort descending; if False, sort ascending
        """
        # Start with all tasks
        tasks = list(self.tasks.values())
        
        # Apply status filter if provided
        if status_filter:
            tasks = [t for t in tasks if t["status"] == status_filter]
        
        # Apply priority filter if provided
        if priority_filter:
            tasks = [t for t in tasks if t["priority"] == priority_filter]
        
        # Sort the results
        # We need special handling for priority to sort by importance
        if sort_by == "priority":
            # Define priority order: high > medium > low
            priority_order = {"high": 3, "medium": 2, "low": 1}
            tasks.sort(
                key=lambda t: priority_order.get(t["priority"], 0),
                reverse=sort_desc
            )
        else:
            # For other fields, sort directly
            tasks.sort(
                key=lambda t: t.get(sort_by, ""),
                reverse=sort_desc
            )
        
        # Convert to Task models and return
        return [Task(**t) for t in tasks]
    
    def update_task(self, task_id: int, task_update: TaskUpdate) -> Optional[Task]:
        """
        Update an existing task with partial data.
        Only updates fields that are provided (not None).
        Returns updated task or None if task doesn't exist.
        """
        task_dict = self.tasks.get(task_id)
        if not task_dict:
            return None
        
        # Update only the fields that were provided
        if task_update.title is not None:
            task_dict["title"] = task_update.title
        if task_update.status is not None:
            task_dict["status"] = task_update.status
        if task_update.priority is not None:
            task_dict["priority"] = task_update.priority
        
        # Always update the timestamp when any field changes
        task_dict["updated_at"] = datetime.now()
        
        return Task(**task_dict)
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task. Returns True if deleted, False if not found."""
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False


# Create a single global instance to use throughout the app
# In a real app with a database, this would be a database connection
task_storage = TaskStorage()
