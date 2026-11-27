import uuid
from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class RCPassage(Base):
    __tablename__ = "rc_passages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    section_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sections.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    raw_text: Mapped[str] = mapped_column(String, nullable=False)
    # Paragraphs schema: [{"index": 1, "text": "...", "word_count": 120, "function": "...", "tone": "..."}]
    paragraphs: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    genre_domain: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    source_attribution: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    content_state: Mapped[str] = mapped_column(String, default="raw_extracted", nullable=False)
    page_start: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    page_end: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    section = relationship("Section", back_populates="rc_passages")
    questions = relationship("Question", back_populates="rc_passage")


class DILRSet(Base):
    __tablename__ = "dilr_sets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    section_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sections.id", ondelete="CASCADE"), nullable=False)
    context_text: Mapped[str] = mapped_column(String, nullable=False)
    tables_data: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    image_assets: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    set_type: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    content_state: Mapped[str] = mapped_column(String, default="raw_extracted", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    section = relationship("Section", back_populates="dilr_sets")
    questions = relationship("Question", back_populates="dilr_set")
