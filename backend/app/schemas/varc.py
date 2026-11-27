from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field


class ParagraphSchema(BaseModel):
    index: int
    text: str
    word_count: int
    function: Optional[str] = None # e.g. "Introduces central paradox"
    tone: Optional[str] = None # e.g. "Critical"
    key_claims: Optional[List[str]] = Field(default_factory=list)


class OptionSchema(BaseModel):
    key: str # 'A', 'B', 'C', 'D'
    text: str
    bounding_box: Optional[List[float]] = None


class QuestionOut(BaseModel):
    id: UUID
    question_number: int
    question_type: str
    prompt: str
    options: Optional[List[Dict[str, Any]]] = None
    is_tita: bool
    content_state: str
    active_answer_key: Optional[str] = None
    is_answer_official: bool = False
    exam_provenance: Optional[str] = None
    exam_title: Optional[str] = None
    passage_index: Optional[int] = None
    sub_question_number: Optional[int] = None
    five_pillars: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class RCPassageOut(BaseModel):
    id: UUID
    title: Optional[str] = None
    raw_text: str
    paragraphs: List[ParagraphSchema]
    word_count: int
    genre_domain: Optional[str] = None
    content_state: str
    exam_title: Optional[str] = None
    exam_year: Optional[int] = None
    exam_slot: Optional[str] = None
    passage_index: Optional[int] = None
    questions: List[QuestionOut] = Field(default_factory=list)

    class Config:
        from_attributes = True


class LearningSessionStateUpdate(BaseModel):
    current_step_index: int
    session_state_snapshot: Dict[str, Any]
    score_increment: int = 0
    step_type: Optional[str] = None
    user_response: Optional[Dict[str, Any]] = None
    is_correct: Optional[bool] = None
    time_spent_seconds: int = 0
