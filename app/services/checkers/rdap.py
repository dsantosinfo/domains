"""RDAP Domain Checker - Checks domain availability via RDAP protocol."""

import httpx
import asyncio
from typing import Optional, Dict
from app.core.config import settings
from app.schemas.domain import DomainStatus
import structlog

logger = structlog.get_logger()

# RDAP servers by TLD
RDAP_SERVERS: Dict[str, str] = {
    ".com": "https://rdap.verisign.com/com/v1/domain/",
    ".net": "https://rdap.verisign.com/net/v1/domain/",
    ".org": "https://rdap.org/",
    ".io": "https://rdap.nic.io/domain/",
    ".ai": "https://rdap.nic.ai/domain/",
    ".co": "https://rdap.nic.co/domain/",
    ".info": "https://rdap.nic.info/domain/",
    ".biz": "https://rdap.nic.biz/domain/",
    ".us": "https://rdap.nic.us/domain/",
    ".uk": "https://rdap.nic.uk/domain/",
    ".de": "https://rdap.denic.de/",
    ".nl": "https://rdap.nic.nl/domain/",
    ".fr": "https://rdap.nic.fr/domain/",
    ".xyz": "https://rdap.nic.xyz/domain/",
    ".online": "https://rdap.nic.online/domain/",
    ".store": "https://rdap.nic.store/domain/",
    ".tech": "https://rdap.nic.tech/domain/",
    ".site": "https://rdap.nic.site/domain/",
    ".app": "https://rdap.nic.google/domain/",
    ".dev": "https://rdap.nic.google/domain/",
}

# Common User-Agents for rotation
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    "DomainSearchAI/1.0 (Domain Availability Checker)",
]


class RDAPChecker:
    """
    Check domain availability using RDAP protocol.
    
    RDAP (Registration Data Access Protocol) is the modern replacement
    for WHOIS, providing structured JSON responses.
    """
    
    def __init__(
        self,
        timeout: int = None,
        max_retries: int = None
    ):
        """
        Initialize RDAP checker.
        
        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retries
        """
        self.timeout = timeout or settings.CHECKER_TIMEOUT
        self.max_retries = max_retries or settings.CHECKER_MAX_RETRIES
        self._user_agent_index = 0
    
    def _get_tld(self, domain: str) -> Optional[str]:
        """Extract TLD from domain name."""
        parts = domain.lower().split(".")
        if len(parts) >= 2:
            # Handle co.uk, com.au, etc.
            if len(parts) >= 3 and parts[-2] in ["co", "com", "org", "gov", "ac"]:
                return "." + ".".join(parts[-2:])
            return "." + parts[-1]
        return None
    
    def _get_server_url(self, domain: str) -> Optional[str]:
        """Get RDAP server URL for domain."""
        tld = self._get_tld(domain)
        if tld and tld in RDAP_SERVERS:
            base_url = RDAP_SERVERS[tld]
            # Remove trailing slash if present
            domain_name = domain.lower().replace(tld.lstrip("."), "").rstrip(".")
            if base_url.endswith("/"):
                return f"{base_url}{domain_name}"
            return f"{base_url}/{domain_name}"
        return None
    
    def _rotate_user_agent(self) -> str:
        """Rotate through user agents."""
        ua = USER_AGENTS[self._user_agent_index % len(USER_AGENTS)]
        self._user_agent_index += 1
        return ua
    
    async def check(self, domain: str) -> dict:
        """
        Check domain availability via RDAP.
        
        Args:
            domain: Domain name to check
            
        Returns:
            dict with domain, status, and method
        """
        domain = domain.lower().strip()
        
        server_url = self._get_server_url(domain)
        if not server_url:
            logger.warning("No RDAP server found", domain=domain, tld=self._get_tld(domain))
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "RDAP",
                "error": "No RDAP server found for TLD"
            }
        
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    headers = {
                        "User-Agent": self._rotate_user_agent(),
                        "Accept": "application/rdap+json, application/json",
                    }
                    
                    response = await client.get(server_url, headers=headers)
                    
                    # 200 = domain exists (TAKEN)
                    # 404 = domain not found (AVAILABLE)
                    # 429 = rate limited
                    # 5xx = server error
                    
                    if response.status_code == 200:
                        logger.info("Domain is registered", domain=domain)
                        return {
                            "domain": domain,
                            "status": DomainStatus.TAKEN,
                            "method": "RDAP"
                        }
                    elif response.status_code == 404:
                        logger.info("Domain is available", domain=domain)
                        return {
                            "domain": domain,
                            "status": DomainStatus.AVAILABLE,
                            "method": "RDAP"
                        }
                    elif response.status_code == 429:
                        # Rate limited - wait and retry
                        retry_after = int(response.headers.get("Retry-After", 2 ** attempt))
                        logger.warning(
                            "Rate limited, retrying",
                            domain=domain,
                            retry_after=retry_after
                        )
                        await asyncio.sleep(retry_after)
                        continue
                    else:
                        logger.warning(
                            "Unexpected RDAP response",
                            domain=domain,
                            status_code=response.status_code
                        )
                        # Treat as error, will fallback to WHOIS
                        return {
                            "domain": domain,
                            "status": DomainStatus.ERROR,
                            "method": "RDAP",
                            "error": f"Unexpected status: {response.status_code}"
                        }
                        
            except httpx.TimeoutException:
                logger.warning("RDAP timeout", domain=domain, attempt=attempt + 1)
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return {
                    "domain": domain,
                    "status": DomainStatus.ERROR,
                    "method": "RDAP",
                    "error": "Timeout"
                }
            except httpx.RequestError as e:
                logger.warning("RDAP request error", domain=domain, error=str(e))
                return {
                    "domain": domain,
                    "status": DomainStatus.ERROR,
                    "method": "RDAP",
                    "error": str(e)
                }
        
        # Max retries exceeded
        return {
            "domain": domain,
            "status": DomainStatus.ERROR,
            "method": "RDAP",
            "error": "Max retries exceeded"
        }
    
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
        semaphore = asyncio.Semaphore(concurrency)
        
        async def check_with_semaphore(domain: str) -> dict:
            async with semaphore:
                # Add small delay to avoid rate limiting
                await asyncio.sleep(0.1)
                return await self.check(domain)
        
        tasks = [check_with_semaphore(domain) for domain in domains]
        results = await asyncio.gather(*tasks)
        return list(results)
