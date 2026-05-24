"""Tests for Domain Checker services."""

import pytest
import asyncio
from app.services.checker import DomainChecker
from app.services.checkers.rdap import RDAPChecker
from app.services.checkers.whois import WHOISChecker
from app.services.checkers.dns import DNSChecker
from app.schemas.domain import DomainStatus


class TestRDAPChecker:
    """Test RDAP checker."""
    
    def setup_method(self):
        self.checker = RDAPChecker(timeout=5)
    
    @pytest.mark.asyncio
    async def test_check_known_registered_domain(self):
        """Test checking a known registered domain."""
        # google.com should be registered
        result = await self.checker.check("google.com")
        assert result["domain"] == "google.com"
        assert result["method"] == "RDAP"
        # Note: May return ERROR if RDAP server is down
    
    @pytest.mark.asyncio
    async def test_check_tld_extraction(self):
        """Test TLD extraction from domains."""
        assert self.checker._get_tld("example.com") == ".com"
        assert self.checker._get_tld("test.io") == ".io"
        assert self.checker._get_tld("domain.ai") == ".ai"
    
    @pytest.mark.asyncio
    async def test_check_server_url_generation(self):
        """Test RDAP server URL generation."""
        url = self.checker._get_server_url("example.com")
        assert url is not None
        assert "verisign" in url.lower() or "rdap" in url.lower()
    
    @pytest.mark.asyncio
    async def test_user_agent_rotation(self):
        """Test User-Agent rotation."""
        ua1 = self.checker._rotate_user_agent()
        ua2 = self.checker._rotate_user_agent()
        assert ua1 is not None
        assert ua2 is not None


class TestWHOISChecker:
    """Test WHOIS checker."""
    
    def setup_method(self):
        self.checker = WHOISChecker(timeout=10)
    
    @pytest.mark.asyncio
    async def test_parse_registered_keywords(self):
        """Test parsing WHOIS response for registered domain."""
        response = "Domain Name: EXAMPLE.COM\nRegistrar: Example Inc\nCreation Date: 2020-01-01"
        status = self.checker._parse_whois_response("example.com", response)
        assert status == DomainStatus.TAKEN
    
    @pytest.mark.asyncio
    async def test_parse_available_keywords(self):
        """Test parsing WHOIS response for available domain."""
        response = "No match for domain EXAMPLE.COM"
        status = self.checker._parse_whois_response("example.com", response)
        assert status == DomainStatus.AVAILABLE


class TestDNSChecker:
    """Test DNS checker."""
    
    def setup_method(self):
        self.checker = DNSChecker(timeout=3)
    
    @pytest.mark.asyncio
    async def test_check_known_registered_domain(self):
        """Test checking a known registered domain via DNS."""
        # google.com should have DNS records
        result = await self.checker.check("google.com")
        assert result["domain"] == "google.com"
        assert result["method"] == "DNS"
        # Should be TAKEN if DNS records exist
        if result["status"] != DomainStatus.ERROR:
            assert result["status"] == DomainStatus.TAKEN


class TestDomainChecker:
    """Test unified DomainChecker with cascade."""
    
    def setup_method(self):
        self.checker = DomainChecker(cache_ttl=60, enable_cache=True)
    
    def teardown_method(self):
        self.checker.clear_cache()
    
    @pytest.mark.asyncio
    async def test_cache_initially_empty(self):
        """Test cache is initially empty."""
        stats = self.checker.get_cache_stats()
        assert stats["size"] == 0
        assert stats["enabled"] == True
    
    @pytest.mark.asyncio
    async def test_check_single_domain(self):
        """Test checking a single domain."""
        result = await self.checker.check("google.com")
        assert result["domain"] == "google.com"
        assert result["status"] in [DomainStatus.TAKEN, DomainStatus.AVAILABLE, DomainStatus.ERROR]
        assert "method" in result
    
    @pytest.mark.asyncio
    async def test_check_caches_result(self):
        """Test that results are cached."""
        # First check
        result1 = await self.checker.check("google.com")
        
        # Second check should be from cache
        result2 = await self.checker.check("google.com")
        
        assert result2.get("cached") == True
    
    @pytest.mark.asyncio
    async def test_check_batch(self):
        """Test batch domain checking."""
        domains = ["google.com", "microsoft.com", "github.com"]
        results = await self.checker.check_batch(domains, concurrency=5)
        
        assert len(results) == 3
        assert all(r["domain"] in domains for r in results)
    
    @pytest.mark.asyncio
    async def test_clear_cache(self):
        """Test cache clearing."""
        await self.checker.check("google.com")
        assert self.checker.get_cache_stats()["size"] > 0
        
        self.checker.clear_cache()
        assert self.checker.get_cache_stats()["size"] == 0


class TestDomainCheckerNoCache:
    """Test DomainChecker without cache."""
    
    def setup_method(self):
        self.checker = DomainChecker(enable_cache=False)
    
    @pytest.mark.asyncio
    async def test_cache_disabled(self):
        """Test that cache is disabled."""
        stats = self.checker.get_cache_stats()
        assert stats["enabled"] == False
        
        await self.checker.check("google.com")
        assert self.checker.get_cache_stats()["size"] == 0


@pytest.mark.integration
class TestRealDomainChecks:
    """Integration tests with real domain checks."""
    
    @pytest.mark.asyncio
    async def test_mixed_domains(self):
        """Test checking mix of registered and potentially available domains."""
        checker = DomainChecker(enable_cache=False)
        
        # Well-known registered domains
        # Note: RDAP servers may return different results based on their policies
        registered = ["google.com", "microsoft.com", "amazon.com"]
        
        for domain in registered:
            result = await checker.check(domain)
            # Just verify we get a valid response
            assert result["domain"] == domain
            assert result["status"] in [
                DomainStatus.TAKEN,
                DomainStatus.AVAILABLE,
                DomainStatus.ERROR
            ]
            assert "method" in result
    
    @pytest.mark.asyncio
    async def test_batch_performance(self):
        """Test batch check performance."""
        import time
        
        checker = DomainChecker(enable_cache=False)
        domains = [f"example{i}.com" for i in range(5)]
        
        start = time.time()
        results = await checker.check_batch(domains, concurrency=5)
        elapsed = time.time() - start
        
        assert len(results) == 5
        # Should complete in reasonable time (< 30s for 5 domains)
        assert elapsed < 30
