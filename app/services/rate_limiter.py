"""Rate limiting and anti-blocking utilities."""

import time
import random
from typing import Optional, Dict
from collections import defaultdict
import structlog

logger = structlog.get_logger()


class RateLimiter:
    """
    Simple rate limiter for API requests.
    
    Prevents sending too many requests in a short time period.
    """
    
    def __init__(
        self,
        calls_per_minute: int = 60,
        burst: int = 10
    ):
        """
        Initialize rate limiter.
        
        Args:
            calls_per_minute: Maximum calls per minute
            burst: Maximum burst calls allowed
        """
        self.calls_per_minute = calls_per_minute
        self.burst = burst
        self.min_interval = 60.0 / calls_per_minute
        
        # Track calls per endpoint
        self._call_times: Dict[str, list[float]] = defaultdict(list)
        self._burst_count: Dict[str, int] = defaultdict(int)
        self._burst_reset: Dict[str, float] = defaultdict(float)
    
    async def wait_if_needed(self, endpoint: str = "default"):
        """
        Wait if rate limit would be exceeded.
        
        Args:
            endpoint: Endpoint identifier
        """
        now = time.time()
        
        # Clean old entries (older than 1 minute)
        self._call_times[endpoint] = [
            t for t in self._call_times[endpoint]
            if now - t < 60
        ]
        
        # Check burst limit
        if endpoint in self._burst_reset:
            if now - self._burst_reset[endpoint] > 1.0:
                self._burst_count[endpoint] = 0
                self._burst_reset[endpoint] = now
        
        if self._burst_count[endpoint] >= self.burst:
            wait_time = 1.0 - (now - self._burst_reset[endpoint])
            if wait_time > 0:
                logger.debug("Burst limit reached, waiting", wait_time=wait_time)
                await asyncio.sleep(wait_time)
                self._burst_count[endpoint] = 0
                self._burst_reset[endpoint] = time.time()
        
        # Check rate limit
        if len(self._call_times[endpoint]) >= self.calls_per_minute:
            oldest = min(self._call_times[endpoint])
            wait_time = 60.0 - (now - oldest)
            if wait_time > 0:
                logger.debug("Rate limit reached, waiting", wait_time=wait_time)
                await asyncio.sleep(wait_time)
                # Clean again after wait
                now = time.time()
                self._call_times[endpoint] = [
                    t for t in self._call_times[endpoint]
                    if now - t < 60
                ]
        
        # Record this call
        self._call_times[endpoint].append(time.time())
        self._burst_count[endpoint] += 1
    
    def get_stats(self, endpoint: str = "default") -> dict:
        """Get rate limit stats for endpoint."""
        now = time.time()
        recent_calls = [
            t for t in self._call_times[endpoint]
            if now - t < 60
        ]
        return {
            "calls_last_minute": len(recent_calls),
            "limit": self.calls_per_minute,
            "burst_count": self._burst_count.get(endpoint, 0),
            "burst_limit": self.burst
        }


class UserAgentRotator:
    """
    Rotate User-Agent strings to avoid detection.
    """
    
    USER_AGENTS = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        # Chrome on Mac
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        # Firefox
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
        # Safari
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        # Bot identifier (honest approach)
        "DomainSearchAI/1.0 (Domain Availability Checker; https://example.com/bot)",
    ]
    
    def __init__(self):
        self._index = 0
    
    def get(self) -> str:
        """Get next User-Agent in rotation."""
        ua = self.USER_AGENTS[self._index % len(self.USER_AGENTS)]
        self._index += 1
        return ua
    
    def get_random(self) -> str:
        """Get random User-Agent."""
        return random.choice(self.USER_AGENTS)


class RequestHeaders:
    """
    Generate realistic request headers.
    """
    
    ACCEPT_LANGUAGES = [
        "en-US,en;q=0.9",
        "en-GB,en;q=0.9",
        "en;q=0.9",
        "de-DE,de;q=0.9,en;q=0.8",
        "fr-FR,fr;q=0.9,en;q=0.8",
        "es-ES,es;q=0.9,en;q=0.8",
    ]
    
    ACCEPT_ENCODINGS = [
        "gzip, deflate, br",
        "gzip, deflate",
        "br, gzip, deflate",
    ]
    
    def __init__(self, user_agent_rotator: UserAgentRotator = None):
        self.ua_rotator = user_agent_rotator or UserAgentRotator()
    
    def get_headers(self, include_accept: bool = True) -> dict:
        """Generate realistic headers."""
        headers = {
            "User-Agent": self.ua_rotator.get(),
        }
        
        if include_accept:
            headers.update({
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": random.choice(self.ACCEPT_LANGUAGES),
                "Accept-Encoding": random.choice(self.ACCEPT_ENCODINGS),
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            })
        
        return headers


# Global instances
_rate_limiter: Optional[RateLimiter] = None
_ua_rotator: Optional[UserAgentRotator] = None
_headers: Optional[RequestHeaders] = None


def get_rate_limiter() -> RateLimiter:
    """Get global rate limiter instance."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter(calls_per_minute=60, burst=10)
    return _rate_limiter


def get_ua_rotator() -> UserAgentRotator:
    """Get global User-Agent rotator."""
    global _ua_rotator
    if _ua_rotator is None:
        _ua_rotator = UserAgentRotator()
    return _ua_rotator


def get_headers() -> RequestHeaders:
    """Get global headers generator."""
    global _headers
    if _headers is None:
        _headers = RequestHeaders()
    return _headers
