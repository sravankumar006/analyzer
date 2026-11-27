import uuid
from datetime import datetime
from typing import Optional, Any
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, JSON, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class LearningSession(Base):
    __tablename__ = "learning_sessions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    module_type: Mapped[str] = mapped_column(String, nullable=False)
    # 'rc_guided', 'pj_interactive', 'ps_matrix', 'ooo_scope', 'sp_cohesion'
    entity_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False) # rc_passages.id or questions.id
    session_status: Mapped[str] = mapped_column(String, default="in_progress", nullable=False)
    # 'in_progress', 'completed', 'abandoned'
    current_step_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_steps: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    session_state_snapshot: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False) # FSM checkpoint
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("Profile", back_populates="learning_sessions")
    steps = relationship("LearningSessionStep", back_populates="session", cascade="all, delete-orphan")


class LearningSessionStep(Base):
    __tablename__ = "learning_session_steps"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("learning_sessions.id", ondelete="CASCADE"), nullable=False)
    step_index: Mapped[int] = mapped_column(Integer, nullable=False)
    step_type: Mapped[str] = mapped_column(String, nullable=False)
    # 'macro_reading', 'paragraph_function', 'author_tone', 'premise_check', 'trap_elimination', 'final_answer', 'strategy_review'
    prompt_presented: Mapped[str] = mapped_column(String, nullable=False)
    user_response: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    session = relationship("LearningSession", back_populates="steps")
