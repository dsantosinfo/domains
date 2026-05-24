"""DNS Domain Checker - Last resort checker using DNS queries."""

import asyncio
from typing import Optional
import structlog

try:
    import dns.asyncresolver
    import dns.exception
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False
    dns = None

from app.core.config import settings
from app.schemas.domain import DomainStatus

logger = structlog.get_logger()


class DNSChecker:
    """
    Check domain availability using DNS queries.
    
    This is the last resort checker when RDAP and WHOIS fail.
    If a domain has DNS records (A, AAAA), it's likely registered.
    If it returns NXDOMAIN, it's likely available.
    """
    
    def __init__(
        self,
        timeout: int = None
    ):
        """
        Initialize DNS checker.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout or 3
        self.nameservers = [
            "8.8.8.8",  # Google
            "8.8.4.4",  # Google
            "1.1.1.1",  # Cloudflare
            "1.0.0.1",  # Cloudflare
        ]
    
    async def _check_record_exists(
        self,
        domain: str,
        record_type: str = "A"
    ) -> bool:
        """
        Check if a DNS record exists for the domain.
        
        Args:
            domain: Domain name
            record_type: DNS record type (A, AAAA, etc.)
            
        Returns:
            True if record exists, False otherwise
        """
        if not DNS_AVAILABLE:
            return False
        
        try:
            resolver = dns.asyncresolver.Resolver()
            resolver.timeout = self.timeout
            resolver.lifetime = self.timeout
            resolver.nameservers = self.nameservers
            
            try:
                await resolver.resolve(domain, record_type)
                return True
            except dns.resolver.NXDOMAIN:
                # Domain does not exist
                return False
            except dns.resolver.NoAnswer:
                # No record of this type, but domain exists
                return False
            except dns.resolver.NoNameservers:
                # DNS server error
                return False
            except dns.exception.Timeout:
                return False
                
        except Exception as e:
            logger.debug("DNS check error", domain=domain, error=str(e))
            return False
    
    async def check(self, domain: str) -> dict:
        """
        Check domain availability via DNS.
        
        Args:
            domain: Domain name to check
            
        Returns:
            dict with domain, status, and method
        """
        domain = domain.lower().strip()
        
        if not DNS_AVAILABLE:
            logger.warning("DNS library not available", domain=domain)
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "DNS",
                "error": "DNS library not installed"
            }
        
        try:
            # Check for A records (IPv4)
            has_a = await self._check_record_exists(domain, "A")
            
            # Check for AAAA records (IPv6)
            has_aaaa = await self._check_record_exists(domain, "AAAA")
            
            # Check for MX records (mail servers)
            has_mx = await self._check_record_exists(domain, "MX")
            
            # If any record exists, domain is likely registered
            if has_a or has_aaaa or has_mx:
                logger.info(
                    "Domain has DNS records",
                    domain=domain,
                    has_a=has_a,
                    has_aaaa=has_aaaa,
                    has_mx=has_mx
                )
                return {
                    "domain": domain,
                    "status": DomainStatus.TAKEN,
                    "method": "DNS",
                    "dns_records": {
                        "A": has_a,
                        "AAAA": has_aaaa,
                        "MX": has_mx
                    }
                }
            
            # No DNS records found - likely available
            # But this is not definitive (domain could be registered but not configured)
            logger.info("No DNS records found", domain=domain)
            return {
                "domain": domain,
                "status": DomainStatus.AVAILABLE,
                "method": "DNS",
                "note": "No DNS records - may still be registered"
            }
            
        except Exception as e:
            logger.warning("DNS check failed", domain=domain, error=str(e))
            return {
                "domain": domain,
                "status": DomainStatus.ERROR,
                "method": "DNS",
                "error": str(e)
            }
    
    async def check_batch(
        self,
        domains: list[str],
        concurrency: int = 20  # Higher concurrency for DNS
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
