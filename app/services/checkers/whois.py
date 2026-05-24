"""WHOIS Domain Checker - Fallback checker using WHOIS protocol."""

import asyncio
from typing import Optional
from datetime import datetime
import structlog

try:
    import whois
    WHOIS_AVAILABLE = True
except ImportError:
    WHOIS_AVAILABLE = False
    whois = None

from app.core.config import settings
from app.schemas.domain import DomainStatus

logger = structlog.get_logger()

# Keywords that indicate a domain is registered
REGISTERED_KEYWORDS = [
    "domain name",
    "registrar",
    "creation date",
    "registered on",
    "status",
    "name server",
    "registrant",
    "whois server",
    "domain status",
    "registered date",
]

# Keywords that indicate a domain is available
AVAILABLE_KEYWORDS = [
    "no match for",
    "no found",
    "not found",
    "not registered",
    "available for",
    "no data found",
    "is free",
    "no entries found",
    "domain not found",
    "no matching record",
]


class WHOISChecker:
    """
    Check domain availability using WHOIS protocol.
    
    This is a fallback checker when RDAP is not available.
    Uses the python-whois library for WHOIS lookups.
    """
    
    def __init__(
        self,
        timeout: int = None
    ):
        """
        Initialize WHOIS checker.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout or 10
    
    def _parse_whois_response(self, domain: str, response: str) -> DomainStatus:
        """
        Parse WHOIS response to determine domain status.
        
        Args:
            domain: Domain name
            response: WHOIS response text
            
        Returns:
            DomainStatus
        """
        if not response:
            return DomainStatus.ERROR
        
        response_lower = response.lower()
        
        # Check for available keywords
        for keyword in AVAILABLE_KEYWORDS:
            if keyword in response_lower:
                logger.info("Domain appears available", domain=domain, keyword=keyword)
                return DomainStatus.AVAILABLE
        
        # Check for registered keywords
        for keyword in REGISTERED_KEYWORDS:
            if keyword in response_lower:
                logger.info("Domain appears registered", domain=domain, keyword=keyword)
                return DomainStatus.TAKEN
        
        # If we can't determine status, assume error
        logger.warning("Could not determine domain status", domain=domain)
        return DomainStatus.ERROR
    
    async def check(self, domain: str) -> dict:
        """
        Check domain availability via WHOIS.
        
        Args:
            domain: Domain name to check
            
        Returns:
            dict with domain, status, and method
        """
        domain = domain.lower().strip()
        
        if not WHOIS_AVAILABLE:
            logger.warning("WHOIS library not available", domain=domain)
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "WHOIS",
                "error": "WHOIS library not installed"
            }
        
        try:
            # Run WHOIS lookup in thread pool (it's blocking)
            loop = asyncio.get_event_loop()
            
            async def do_whois():
                try:
                    w = whois.whois(domain)
                    return w
                except Exception as e:
                    # Some domains raise exceptions when not found
                    return {"error": str(e), "domain": domain}
            
            result = await asyncio.wait_for(
                loop.run_in_executor(None, do_whois),
                timeout=self.timeout
            )
            
            # Check if we got a valid response
            if isinstance(result, dict) and "error" in result:
                error_msg = result["error"].lower()
                
                # Check if error indicates availability
                for keyword in AVAILABLE_KEYWORDS:
                    if keyword in error_msg:
                        return {
                            "domain": domain,
                            "status": DomainStatus.AVAILABLE,
                            "method": "WHOIS"
                        }
                
                return {
                    "domain": domain,
                    "status": DomainStatus.ERROR,
                    "method": "WHOIS",
                    "error": result["error"]
                }
            
            # Check if domain has creation date (registered)
            if hasattr(result, "creation_date") and result.creation_date:
                logger.info("Domain is registered", domain=domain)
                return {
                    "domain": domain,
                    "status": DomainStatus.TAKEN,
                    "method": "WHOIS",
                    "creation_date": str(result.creation_date)
                }
            
            # Check domain_name field
            if hasattr(result, "domain_name") and result.domain_name:
                logger.info("Domain is registered", domain=domain)
                return {
                    "domain": domain,
                    "status": DomainStatus.TAKEN,
                    "method": "WHOIS"
                }
            
            # If we can't determine, assume available
            logger.info("Domain appears available (no WHOIS data)", domain=domain)
            return {
                "domain": domain,
                "status": DomainStatus.AVAILABLE,
                "method": "WHOIS"
            }
            
        except asyncio.TimeoutError:
            logger.warning("WHOIS timeout", domain=domain)
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "WHOIS",
                "error": "Timeout"
            }
        except Exception as e:
            logger.warning("WHOIS error", domain=domain, error=str(e))
            error_str = str(e).lower()
            
            # Check if error indicates availability
            for keyword in AVAILABLE_KEYWORDS:
                if keyword in error_str:
                    return {
                        "domain": domain,
                        "status": DomainStatus.AVAILABLE,
                        "method": "WHOIS"
                    }
            
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "WHOIS",
                "error": str(e)
            }
    
    async def check_batch(
        self,
        domains: list[str],
        concurrency: int = 5  # Lower concurrency for WHOIS
    ) -> list[dict]:
        """
        Check multiple domains with controlled concurrency.
        
        Args:
            domains: List of domains to check
            concurrency: Maximum concurrent requests
            
        Returns:
            List of check results
        """
        semaphore = asyncio.Semaphore(concurrency)
        
        async def check_with_semaphore(domain: str) -> dict:
            async with semaphore:
                return await self.check(domain)
        
        tasks = [check_with_semaphore(domain) for domain in domains]
        results = await asyncio.gather(*tasks)
        return list(results)
