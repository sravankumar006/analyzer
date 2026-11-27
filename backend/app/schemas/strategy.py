from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field


class StrategyCreate(BaseModel):
    title: str
    section: str = "VARC" # 'VARC', 'DILR', 'QA'
    question_type: str
    when_to_use: str
    steps: List[str]
    worked_example: Dict[str, Any]
    time_saving_benefit: str
    limitations: str


class StrategyOut(BaseModel):
    id: UUID
    title: str
    section: str
    question_type: str
    when_to_use: str
    steps: List[str]
    worked_example: Dict[str, Any]
    time_saving_benefit: str
    limitations: str
    is_system_verified: bool
    mastery_level: Optional[str] = "discovered" # When requested in user context
    practice_attempts: Optional[int] = 0
    successful_attempts: Optional[int] = 0
    personal_notes: Optional[str] = None

    class Config:
        from_attributes = True


class UserStrategyUpdate(BaseModel):
    personal_notes: Optional[str] = None
    mastery_level: Optional[str] = None
