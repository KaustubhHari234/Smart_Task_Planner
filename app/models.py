from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


class GoalIn(BaseModel):
    title: str = Field(..., example="Launch MVP in 2 weeks")
    description: Optional[str] = Field(None, example="Include landing page, alpha users")
    target_date: Optional[str] = Field(None, example="2025-11-01")


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str]
    depends_on: List[str] = []
    duration_days: int
    start_date: Optional[str]
    end_date: Optional[str]
    assignee: Optional[str]
    priority: Optional[str]


class PlanOut(BaseModel):
    goal: GoalIn
    tasks: List[Task]
    generated_at: str