"""Pydantic schemas for domain operations."""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class DomainStatus(str, Enum):
    """Domain availability status."""
    AVAILABLE = "AVAILABLE"
    TAKEN = "TAKEN"
    PREMIUM = "PREMIUM"
    ERROR = "ERROR"


class GeneratorOptions(BaseModel):
    """Options for domain generation."""
    prefixes: bool = True
    suffixes: bool = True
    hyphen: bool = True
    numbers: bool = False


class DomainGenerateRequest(BaseModel):
    """Request schema for domain generation."""
    keywords: list[str] = Field(..., min_length=1, description="List of keywords")
    tlds: Optional[list[str]] = None
    options: Optional[GeneratorOptions] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "keywords": ["energy", "on"],
                "tlds": [".com", ".io"],
                "options": {
                    "prefixes": True,
                    "suffixes": True,
                    "hyphen": True
                }
            }
        }


class DomainGenerateResponse(BaseModel):
    """Response schema for domain generation."""
    domains: list[str]
    count: int
    limit_reached: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "domains": [
                    "energyon.com",
                    "energyon.io",
                    "getenergyon.com",
                    "energyonapp.io",
                    "energy-on.com"
                ],
                "count": 5,
                "limit_reached": False
            }
        }


class DomainCheckRequest(BaseModel):
    """Request schema for domain checking."""
    domains: list[str] = Field(..., min_length=1, max_length=100)
    
    class Config:
        json_schema_extra = {
            "example": {
                "domains": ["energyon.com", "getenergy.io"]
            }
        }


class DomainCheckResult(BaseModel):
    """Result for a single domain check."""
    domain: str
    status: DomainStatus
    method: Optional[str] = None  # RDAP, WHOIS, DNS


class DomainCheckResponse(BaseModel):
    """Response schema for domain checking."""
    results: list[DomainCheckResult]
    count: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "domain": "energyon.com",
                        "status": "AVAILABLE",
                        "method": "RDAP"
                    }
                ],
                "count": 1
            }
        }


class DomainSearchRequest(BaseModel):
    """Request schema for complete domain search."""
    keywords: list[str] = Field(..., min_length=1)
    tlds: Optional[list[str]] = None
    options: Optional[GeneratorOptions] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "keywords": ["energy", "on"],
                "tlds": [".com", ".io"]
            }
        }


class JobStatus(str, Enum):
    """Job processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class DomainSearchResponse(BaseModel):
    """Response schema for domain search (creates async job)."""
    job_id: str
    status: JobStatus
    estimated_time: Optional[int] = None  # seconds
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "abc123-def456",
                "status": "pending",
                "estimated_time": 30
            }
        }


class DomainSearchResultResponse(BaseModel):
    """Response schema for job status/results."""
    job_id: str
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    results: Optional[list[DomainCheckResult]] = None
    summary: Optional[dict] = None
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "abc123",
                "status": "done",
                "progress": 100,
                "results": [
                    {"domain": "energyon.com", "status": "AVAILABLE"}
                ],
                "summary": {
                    "total": 50,
                    "available": 35,
                    "taken": 15
                }
            }
        }
