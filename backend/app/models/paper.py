import uuid
from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import String, Integer, Float, Boolean, BigInteger, DateTime, ForeignKey, CheckConstraint, JSON, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class ExamPaper(Base):
    __tablename__ = "exam_papers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    slot: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    storage_path: Mapped[str] = mapped_column(String, nullable=False)
    file_hash: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    total_pages: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String, default="uploaded", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    uploader = relationship("Profile", back_populates="exam_papers")
    processing_jobs = relationship("PaperProcessingJob", back_populates="paper", cascade="all, delete-orphan")
    sections = relationship("Section", back_populates="paper", cascade="all, delete-orphan")


class PaperProcessingJob(Base):
    __tablename__ = "paper_processing_jobs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    paper_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("exam_papers.id", ondelete="CASCADE"), nullable=False)
    job_status: Mapped[str] = mapped_column(String, default="pending", nullable=False)
    current_step: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    progress_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    pages_processed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_log: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    paper = relationship("ExamPaper", back_populates="processing_jobs")
    extraction_results = relationship("ExtractionResult", back_populates="job", cascade="all, delete-orphan")


class ExtractionResult(Base):
    __tablename__ = "extraction_results"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("paper_processing_jobs.id", ondelete="CASCADE"), nullable=False)
    paper_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("exam_papers.id", ondelete="CASCADE"), nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    element_type: Mapped[str] = mapped_column(String, nullable=False)
    raw_text: Mapped[str] = mapped_column(String, nullable=False)
    bounding_box: Mapped[Any] = mapped_column(JSON, nullable=False) # [x0, y0, x1, y1]
    font_metadata: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    is_uncertain: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    uncertainty_reason: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    job = relationship("PaperProcessingJob", back_populates="extraction_results")


class Section(Base):
    __tablename__ = "sections"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    paper_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("exam_papers.id", ondelete="CASCADE"), nullable=False)
    section_type: Mapped[str] = mapped_column(String, nullable=False) # 'VARC', 'DILR', 'QA'
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    paper = relationship("ExamPaper", back_populates="sections")
    rc_passages = relationship("RCPassage", back_populates="section", cascade="all, delete-orphan")
    dilr_sets = relationship("DILRSet", back_populates="section", cascade="all, delete-orphan")
    questions = relationship("Question", back_populates="section", cascade="all, delete-orphan")
