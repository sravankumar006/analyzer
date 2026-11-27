import uuid
from datetime import datetime
from typing import Optional, Any
from sqlalchemy import String, Float, Boolean, DateTime, ForeignKey, JSON, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class AIExplanation(Base):
    __tablename__ = "ai_explanations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    derived_answer: Mapped[str] = mapped_column(String, nullable=False)
    is_answer_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # The Five Mandated Pillars
    recognition_trick: Mapped[str] = mapped_column(String, nullable=False)
    solving_strategy: Mapped[str] = mapped_column(String, nullable=False)
    time_saver: Mapped[str] = mapped_column(String, nullable=False)
    common_traps: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    strategy_limitations: Mapped[str] = mapped_column(String, nullable=False)

    # Evidence & Grounding
    passage_citations: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    evidence_grounding_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    option_breakdowns: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False)

    # Model Provenance
    model_identifier: Mapped[str] = mapped_column(String, nullable=False)
    prompt_template_version: Mapped[str] = mapped_column(String, nullable=False)
    temperature_used: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_expert_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    question = relationship("Question", back_populates="ai_explanations")
