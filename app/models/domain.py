"""Domain search and results models."""

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum, JSON, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import enum

from app.db.base import Base
from app.models.user import PlanType


class DomainStatus(str, enum.Enum):
    """Domain availability status."""
    AVAILABLE = "available"
    TAKEN = "taken"
    PREMIUM = "premium"
    ERROR = "error"


class JobStatus(str, enum.Enum):
    """Job processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class DomainSearch(Base):
    """Domain search history."""
    
    __tablename__ = "domain_searches"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    keywords: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False
    )
    tlds: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=True
    )
    options: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )
    total_domains: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    available_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    taken_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="searches")
    results = relationship("DomainResult", back_populates="search", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<DomainSearch(id={self.id}, user_id={self.user_id}, keywords={self.keywords})>"
    
    def to_dict(self) -> dict:
        """Convert search to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "keywords": self.keywords,
            "tlds": self.tlds,
            "options": self.options,
            "total_domains": self.total_domains,
            "available_count": self.available_count,
            "taken_count": self.taken_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class DomainResult(Base):
    """Domain check results."""
    
    __tablename__ = "domain_results"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    search_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("domain_searches.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    domain: Mapped[str] = mapped_column(
        String(255),
        index=True,
        nullable=False
    )
    status: Mapped[DomainStatus] = mapped_column(
        SQLEnum(DomainStatus),
        nullable=False
    )
    method: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True  # RDAP, WHOIS, DNS
    )
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    search = relationship("DomainSearch", back_populates="results")
    
    def __repr__(self) -> str:
        return f"<DomainResult(domain={self.domain}, status={self.status})>"
    
    def to_dict(self) -> dict:
        """Convert result to dictionary."""
        return {
            "id": str(self.id),
            "search_id": str(self.search_id),
            "domain": self.domain,
            "status": self.status.value,
            "method": self.method,
            "checked_at": self.checked_at.isoformat() if self.checked_at else None,
        }


class Job(Base):
    """Async job tracking."""
    
    __tablename__ = "jobs"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    task_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False  # domain_search, domain_check, etc.
    )
    status: Mapped[JobStatus] = mapped_column(
        SQLEnum(JobStatus),
        default=JobStatus.PENDING,
        nullable=False,
        index=True
    )
    progress: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    result_data: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )
    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    
    # Relationships
    user = relationship("User", back_populates="jobs")
    
    def __repr__(self) -> str:
        return f"<Job(id={self.id}, status={self.status}, task={self.task_type})>"
    
    def to_dict(self) -> dict:
        """Convert job to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "task_type": self.task_type,
            "status": self.status.value,
            "progress": self.progress,
            "result_data": self.result_data,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


# Add back-references to User model
from app.models.user import User
User.searches = relationship("DomainSearch", back_populates="user", cascade="all, delete-orphan")
User.jobs = relationship("Job", back_populates="user", cascade="all, delete-orphan")
