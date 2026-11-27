import uuid
from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, JSON, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    section_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sections.id", ondelete="CASCADE"), nullable=False)
    passage_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("rc_passages.id", ondelete="SET NULL"), nullable=True)
    dilr_set_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("dilr_sets.id", ondelete="SET NULL"), nullable=True)
    question_number: Mapped[int] = mapped_column(Integer, nullable=False)
    question_type: Mapped[str] = mapped_column(String, nullable=False)
    # Types: 'rc_mcq', 'para_jumble', 'para_summary', 'odd_one_out', 'sentence_placement', 'dilr_mcq', 'dilr_tita', 'qa_mcq', 'qa_tita'
    prompt: Mapped[str] = mapped_column(String, nullable=False)
    options: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True) # [{"key": "A", "text": "...", "bbox": [...]}]
    is_tita: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    content_state: Mapped[str] = mapped_column(String, default="raw_extracted", nullable=False)
    extraction_confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    source_page: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bounding_box: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    section = relationship("Section", back_populates="questions")
    rc_passage = relationship("RCPassage", back_populates="questions")
    dilr_set = relationship("DILRSet", back_populates="questions")
    answer_key_sources = relationship("AnswerKeySource", back_populates="question", cascade="all, delete-orphan")
    revisions = relationship("QuestionRevision", back_populates="question", cascade="all, delete-orphan")
    ai_explanations = relationship("AIExplanation", back_populates="question", cascade="all, delete-orphan")
    user_attempts = relationship("UserAttempt", back_populates="question", cascade="all, delete-orphan")


class AnswerKeySource(Base):
    __tablename__ = "answer_key_sources"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    correct_answer: Mapped[str] = mapped_column(String, nullable=False)
    source_type: Mapped[str] = mapped_column(String, nullable=False)
    # 'official_convenor', 'coaching_consensus', 'unverified_draft', 'ai_derived'
    source_document_url: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    verification_notes: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active_key: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    question = relationship("Question", back_populates="answer_key_sources")


class QuestionRevision(Base):
    __tablename__ = "question_revisions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    revised_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_state: Mapped[Any] = mapped_column(JSON, nullable=False)
    new_state: Mapped[Any] = mapped_column(JSON, nullable=False)
    change_reason: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    question = relationship("Question", back_populates="revisions")


class UserAttempt(Base):
    __tablename__ = "user_attempts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    selected_answer: Mapped[str] = mapped_column(String, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attempt_mode: Mapped[str] = mapped_column(String, default="untimed_practice", nullable=False)
    # 'timed_test', 'untimed_practice', 'guided_learning'
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("Profile", back_populates="user_attempts")
    question = relationship("Question", back_populates="user_attempts")
