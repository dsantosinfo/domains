"""Unified Domain Checker - Cascade checker with RDAP -> WHOIS -> DNS fallback."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional
import structlog

from app.schemas.domain import DomainStatus
from app.services.checkers.rdap import RDAPChecker
from app.services.checkers.whois import WHOISChecker
from app.services.checkers.dns import DNSChecker

logger = structlog.get_logger()


class DomainChecker:
    """
    Unified domain availability checker with cascade fallback.
    
    Strategy:
    1. Try RDAP (most reliable, structured data)
    2. Fallback to WHOIS (if RDAP fails)
    3. Fallback to DNS (last resort)
    
    Includes caching to avoid repeated lookups.
    """
    
    def __init__(
        self,
        cache_ttl: int = 3600,  # 1 hour
        enable_cache: bool = True
    ):
        """
        Initialize unified domain checker.
        
        Args:
            cache_ttl: Cache time-to-live in seconds
            enable_cache: Whether to enable caching
        """
        self.rdap = RDAPChecker()
        self.whois = WHOISChecker()
        self.dns = DNSChecker()
        
        self.cache: dict[str, dict] = {}
        self.cache_ttl = cache_ttl
        self.enable_cache = enable_cache
        
        logger.info("DomainChecker initialized", cache_enabled=enable_cache)
    
    def _get_from_cache(self, domain: str) -> Optional[dict]:
        """Get domain check result from cache."""
        if not self.enable_cache:
            return None
        
        if domain in self.cache:
            cached = self.cache[domain]
            cached_at = cached.get("cached_at")
            
            if cached_at:
                age = (datetime.now() - cached_at).total_seconds()
                if age < self.cache_ttl:
                    logger.debug("Cache hit", domain=domain, age=age)
                    result = cached["result"].copy()
                    result["cached"] = True
                    return result
            
            # Cache expired
            del self.cache[domain]
        
        return None
    
    def _set_cache(self, domain: str, result: dict):
        """Store domain check result in cache."""
        if not self.enable_cache:
            return
        
        self.cache[domain] = {
            "result": result,
            "cached_at": datetime.now()
        }
        logger.debug("Cache set", domain=domain)
    
    def _cleanup_cache(self):
        """Remove expired entries from cache."""
        now = datetime.now()
        expired = [
            domain for domain, data in self.cache.items()
            if (now - data["cached_at"]).total_seconds() >= self.cache_ttl
        ]
        for domain in expired:
            del self.cache[domain]
        
        if expired:
            logger.debug("Cache cleanup", removed=len(expired))
    
    async def check(self, domain: str) -> dict:
        """
        Check domain availability using cascade strategy.
        
        Args:
            domain: Domain name to check
            
        Returns:
            dict with domain, status, method, and optional fields
        """
        domain = domain.lower().strip()
        
        # Check cache first
        cached_result = self._get_from_cache(domain)
        if cached_result:
            return cached_result
        
        logger.info("Checking domain", domain=domain)
        result = None
        
        # Strategy 1: RDAP (primary)
        try:
            logger.debug("Trying RDAP", domain=domain)
            result = await self.rdap.check(domain)
            
            if result["status"] != DomainStatus.ERROR:
                logger.info("RDAP success", domain=domain, status=result["status"])
                self._set_cache(domain, result)
                return result
            
            logger.debug("RDAP failed, trying WHOIS", domain=domain)
            
        except Exception as e:
            logger.warning("RDAP exception", domain=domain, error=str(e))
        
        # Strategy 2: WHOIS (fallback)
        try:
            logger.debug("Trying WHOIS", domain=domain)
            result = await self.whois.check(domain)
            
            if result["status"] != DomainStatus.ERROR:
                logger.info("WHOIS success", domain=domain, status=result["status"])
                self._set_cache(domain, result)
                return result
            
            logger.debug("WHOIS failed, trying DNS", domain=domain)
            
        except Exception as e:
            logger.warning("WHOIS exception", domain=domain, error=str(e))
        
        # Strategy 3: DNS (last resort)
        try:
            logger.debug("Trying DNS", domain=domain)
            result = await self.dns.check(domain)
            
            if result["status"] != DomainStatus.ERROR:
                logger.info("DNS success", domain=domain, status=result["status"])
                self._set_cache(domain, result)
                return result
            
        except Exception as e:
            logger.warning("DNS exception", domain=domain, error=str(e))
        
        # All methods failed
        logger.error("All check methods failed", domain=domain)
        result = {
            "domain": domain,
            "status": DomainStatus.ERROR,
            "method": "ALL",
            "error": "All check methods failed"
        }
        self._set_cache(domain, result)
        return result
    
    async def check_batch(
        self,
        domains: list[str],
        concurrency: int = 10
    ) -> list[dict]:
        """
        Check multiple domains with controlled concurrency.
        
        Args:
            domains: List of domains to check
            concurrency: Maximum concurrent requests
            
        Returns:
            List of check results
        """
        # Cleanup cache before batch operation
        self._cleanup_cache()
        
        semaphore = asyncio.Semaphore(concurrency)
        
        async def check_with_semaphore(domain: str) -> dict:
            async with semaphore:
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.05)
                return await self.check(domain)
        
        tasks = [check_with_semaphore(domain) for domain in domains]
        results = await asyncio.gather(*tasks)
        
        # Log summary
        total = len(results)
        available = sum(1 for r in results if r["status"] == DomainStatus.AVAILABLE)
        taken = sum(1 for r in results if r["status"] == DomainStatus.TAKEN)
        error = sum(1 for r in results if r["status"] == DomainStatus.ERROR)
        
        logger.info(
            "Batch check complete",
            total=total,
            available=available,
            taken=taken,
            error=error
        )
        
        return list(results)
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        return {
            "size": len(self.cache),
            "ttl": self.cache_ttl,
            "enabled": self.enable_cache
        }
    
    def clear_cache(self):
        """Clear all cached results."""
        self.cache.clear()
        logger.info("Cache cleared")
