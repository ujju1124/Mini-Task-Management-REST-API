"""
Data models for tasks.
These classes define the structure and validation rules for our task objects.
"""

from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict


# Using Pydantic's Literal for allowed values (more Pydantic-native than Enum)
# Literal restricts the field to only these exact string values
TaskStatus = Literal["todo", "in_progress", "done"]
TaskPriority = Literal["low", "medium", "high"]


# Request model: what the client sends when creating a task
class TaskCreate(BaseModel):
    """Data required to create a new task"""
    title: str = Field(..., min_length=1)  # '...' means required, min_length=1 means non-empty
    status: Optional[TaskStatus] = "todo"  # Optional with default
    priority: Optional[TaskPriority] = "medium"  # Optional with default
    
    @field_validator('title')
    @classmethod
    def title_must_not_be_only_whitespace(cls, v):
        """Ensure title contains actual content, not just spaces"""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty or only whitespace')
        return v.strip()  # Clean up any extra spaces


# Request model: what the client sends when updating a task
class TaskUpdate(BaseModel):
    """Data allowed when updating a task - all fields optional for partial updates"""
    title: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    
    @field_validator('title')
    @classmethod
    def title_must_not_be_only_whitespace(cls, v):
        """If title is provided, ensure it has actual content"""
        if v is not None and (not v or not v.strip()):
            raise ValueError('Title cannot be empty or only whitespace')
        return v.strip() if v else v


# Response model: what the API returns to the client
class Task(BaseModel):
    """Complete task object with all fields including auto-generated ones"""
    id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime
    
    # Pydantic V2 configuration - no need for use_enum_values with Literal
