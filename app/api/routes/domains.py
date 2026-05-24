"""Domain API routes."""

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import Annotated
import uuid
import asyncio

from app.db.session import get_db
from app.models.user import User
from app.models.domain import DomainSearch, DomainResult, DomainStatus as ModelDomainStatus, Job, JobStatus as ModelJobStatus
from app.schemas.domain import (
    DomainGenerateRequest,
    DomainGenerateResponse,
    DomainCheckRequest,
    DomainCheckResponse,
    DomainCheckResult,
    DomainStatus,
    DomainSearchRequest,
    DomainSearchResponse,
    DomainSearchResultResponse,
    JobStatus,
)
from app.services.generator import DomainGenerator
from app.services.checker import DomainChecker
from app.api.deps import CurrentUser

router = APIRouter(prefix="/domains", tags=["domains"])

# In-memory store for jobs (temporary - will be fully DB-based in Sprint 4)
jobs_store: dict[str, dict] = {}

# Shared checker instance
_checker: DomainChecker = None


def get_checker() -> DomainChecker:
    """Get or create domain checker instance."""
    global _checker
    if _checker is None:
        _checker = DomainChecker(cache_ttl=3600, enable_cache=True)
    return _checker


def _convert_status_to_schema(model_status: ModelDomainStatus) -> DomainStatus:
    """Convert model DomainStatus to schema DomainStatus."""
    return DomainStatus(model_status.value)


@router.post("/generate", response_model=DomainGenerateResponse)
async def generate_domains(
    request: DomainGenerateRequest,
    current_user: CurrentUser
):
    """
    Generate domain variations from keywords.
    
    Requires authentication.
    """
    generator = DomainGenerator()
    
    # Generate domains
    options = request.options.model_dump() if request.options else {}
    domains, limit_reached = generator.generate_with_count(
        keywords=request.keywords,
        tlds=request.tlds,
        options=options
    )
    
    return DomainGenerateResponse(
        domains=domains,
        count=len(domains),
        limit_reached=limit_reached
    )


@router.post("/check", response_model=DomainCheckResponse)
async def check_domains(
    request: DomainCheckRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Check domain availability using RDAP/WHOIS/DNS.
    
    Uses cascade strategy:
    1. RDAP (primary)
    2. WHOIS (fallback)
    3. DNS (last resort)
    
    Results are cached for 1 hour to improve performance.
    Updates user's daily check count.
    """
    # Check user's daily limit
    plan_limits = {
        "free": 50,
        "pro": 1000,
        "enterprise": -1,
    }
    limit = plan_limits.get(current_user.plan.value, 50)
    
    if limit > 0 and current_user.daily_checks + len(request.domains) > limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "LIMIT_EXCEEDED",
                "message": f"Daily limit exceeded. Your plan allows {limit} checks per day.",
                "used": current_user.daily_checks,
                "limit": limit
            }
        )
    
    checker = get_checker()
    
    # Check domains
    results_data = await checker.check_batch(request.domains, concurrency=10)
    
    # Convert to response format
    results = []
    for r in results_data:
        results.append(DomainCheckResult(
            domain=r["domain"],
            status=r["status"],
            method=r.get("method", "UNKNOWN")
        ))
    
    # Update user's daily check count
    current_user.daily_checks += len(request.domains)
    await db.commit()
    
    return DomainCheckResponse(
        results=results,
        count=len(results)
    )


@router.post("/search", response_model=DomainSearchResponse)
async def search_domains(
    request: DomainSearchRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Complete domain search pipeline.
    
    1. Generates domain variations from keywords
    2. Creates a job to check availability
    3. Returns job_id for polling results
    
    This is the main endpoint for domain discovery.
    Requires authentication.
    """
    job_id = str(uuid.uuid4())
    
    # Generate domains first
    generator = DomainGenerator()
    options = request.options.model_dump() if request.options else {}
    domains, _ = generator.generate_with_count(
        keywords=request.keywords,
        tlds=request.tlds,
        options=options
    )
    
    # Check user's daily limit
    plan_limits = {
        "free": 50,
        "pro": 1000,
        "enterprise": -1,
    }
    limit = plan_limits.get(current_user.plan.value, 50)
    
    if limit > 0 and current_user.daily_checks + len(domains) > limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "LIMIT_EXCEEDED",
                "message": f"Daily limit exceeded. Your plan allows {limit} checks per day.",
                "used": current_user.daily_checks,
                "limit": limit
            }
        )
    
    # Create job in database
    job = Job(
        id=uuid.UUID(job_id),
        user_id=current_user.id,
        task_type="domain_search",
        status=ModelJobStatus.PENDING,
        progress=0,
    )
    db.add(job)
    
    # Create domain search record
    search = DomainSearch(
        user_id=current_user.id,
        keywords=request.keywords,
        tlds=request.tlds or [],
        options=options if options else None,
        total_domains=len(domains),
    )
    db.add(search)
    
    await db.commit()
    
    # Store job in memory for quick access (will be fully DB in Sprint 4)
    jobs_store[job_id] = {
        "status": JobStatus.PENDING,
        "progress": 0,
        "domains": domains,
        "results": None,
        "error": None,
        "search_id": search.id,
        "job_db_id": job.id
    }
    
    # Start async processing
    asyncio.create_task(_process_search_job(job_id, current_user.id, db))
    
    # Estimate time based on domain count
    estimated_time = min(len(domains) * 2, 60)
    
    return DomainSearchResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        estimated_time=estimated_time
    )


@router.get("/search/{job_id}", response_model=DomainSearchResultResponse)
async def get_search_results(
    job_id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Get status and results of a domain search job.
    
    Poll this endpoint until status is 'done' or 'failed'.
    """
    # First try to get from database
    try:
        job_uuid = uuid.UUID(job_id)
        result = await db.execute(
            select(Job).where(Job.id == job_uuid).where(Job.user_id == current_user.id)
        )
        job_db = result.scalar_one_or_none()
        
        if job_db:
            # Get results from database if job is done
            if job_db.status == ModelJobStatus.DONE:
                search_result = await db.execute(
                    select(DomainSearch).where(DomainSearch.id == job_db.result_data.get("search_id"))
                )
                search = search_result.scalar_one_or_none()
                
                if search:
                    results_result = await db.execute(
                        select(DomainResult).where(DomainResult.search_id == search.id)
                    )
                    db_results = results_result.scalars().all()
                    
                    results = [
                        DomainCheckResult(
                            domain=r.domain,
                            status=r.status.value,
                            method=r.method
                        )
                        for r in db_results
                    ]
                    
                    return DomainSearchResultResponse(
                        job_id=job_id,
                        status=JobStatus.DONE,
                        progress=job_db.progress,
                        results=results,
                        summary={
                            "total": len(results),
                            "available": sum(1 for r in results if r.status == DomainStatus.AVAILABLE),
                            "taken": sum(1 for r in results if r.status == DomainStatus.TAKEN)
                        }
                    )
            
            # Return processing status
            return DomainSearchResultResponse(
                job_id=job_id,
                status=JobStatus(job_db.status.value),
                progress=job_db.progress,
                error=job_db.error_message
            )
    except ValueError:
        pass
    
    # Fallback to in-memory store
    if job_id not in jobs_store:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_store[job_id]
    
    response = DomainSearchResultResponse(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        results=job["results"],
        error=job["error"]
    )
    
    # Add summary if done
    if job["status"] == JobStatus.DONE and job["results"]:
        available = sum(1 for r in job["results"] if r.status == DomainStatus.AVAILABLE)
        taken = sum(1 for r in job["results"] if r.status == DomainStatus.TAKEN)
        response.summary = {
            "total": len(job["results"]),
            "available": available,
            "taken": taken
        }
    
    return response


async def _process_search_job(job_id: str, user_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Process a search job asynchronously.
    
    Uses real domain checker (RDAP/WHOIS/DNS).
    """
    job = jobs_store.get(job_id)
    if not job:
        return
    
    job["status"] = JobStatus.PROCESSING
    job["progress"] = 10
    
    # Get checker
    checker = get_checker()
    
    # Check all domains
    domains = job["domains"]
    results_data = await checker.check_batch(domains, concurrency=10)
    
    # Get search record
    search_result = await db.execute(
        select(DomainSearch).where(DomainSearch.id == job.get("search_id"))
    )
    search = search_result.scalar_one_or_none()
    
    if search:
        # Save results to database
        available_count = 0
        taken_count = 0
        
        for r in results_data:
            status = r["status"]
            if status == DomainStatus.AVAILABLE:
                available_count += 1
            elif status == DomainStatus.TAKEN:
                taken_count += 1
            
            result = DomainResult(
                search_id=search.id,
                domain=r["domain"],
                status=ModelDomainStatus(r["status"]),
                method=r.get("method"),
            )
            db.add(result)
        
        # Update search counts
        search.available_count = available_count
        search.taken_count = taken_count
        
        # Update user's daily check count
        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.daily_checks += len(domains)
    
    # Convert to response format
    results = []
    for r in results_data:
        results.append(DomainCheckResult(
            domain=r["domain"],
            status=r["status"],
            method=r.get("method", "UNKNOWN")
        ))
        # Update progress
        job["progress"] = 10 + int((len(results) / len(domains)) * 80)
    
    job["results"] = results
    job["status"] = JobStatus.DONE
    job["progress"] = 100
    
    # Update job in database
    if "job_db_id" in job:
        db_job_result = await db.execute(
            select(Job).where(Job.id == job["job_db_id"])
        )
        db_job = db_job_result.scalar_one_or_none()
        if db_job:
            db_job.status = ModelJobStatus.DONE
            db_job.progress = 100
            db_job.result_data = {"search_id": str(job.get("search_id"))}
            db_job.completed_at = datetime.utcnow()
    
    await db.commit()
