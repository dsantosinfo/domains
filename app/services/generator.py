"""Domain Generator Service - Creates domain name variations."""

from typing import Optional
from app.core.config import settings


class DomainGenerator:
    """
    Service for generating domain name variations from keywords.
    
    Features:
    - Base combinations (keyword + TLD)
    - Prefix additions (get, try, my, etc.)
    - Suffix additions (app, hub, lab, etc.)
    - Hyphen variations
    - Number additions (optional)
    """
    
    # Common prefixes for domain names
    PREFIXES = [
        "get",
        "try", 
        "my",
        "the",
        "go",
        "use",
        "join",
        "hello",
        "with",
        "weare"
    ]
    
    # Common suffixes for domain names
    SUFFIXES = [
        "app",
        "hub",
        "lab",
        "hq",
        "io",
        "ai",
        "box",
        "now",
        "pro",
        "tech"
    ]
    
    # Number patterns (optional)
    NUMBERS = ["24", "365", "100", "1", "2", "3"]
    
    def __init__(self, max_domains: int = None):
        """
        Initialize the domain generator.
        
        Args:
            max_domains: Maximum number of domains to generate
        """
        self.max_domains = max_domains or settings.MAX_DOMAINS_GENERATED
    
    def generate(
        self,
        keywords: list[str],
        tlds: Optional[list[str]] = None,
        prefixes: bool = True,
        suffixes: bool = True,
        hyphen: bool = True,
        numbers: bool = False
    ) -> list[str]:
        """
        Generate domain variations from keywords.
        
        Args:
            keywords: List of keywords to combine
            tlds: List of TLDs to use (default: from settings)
            prefixes: Whether to add prefixes
            suffixes: Whether to add suffixes
            hyphen: Whether to add hyphen variations
            numbers: Whether to add number variations
            
        Returns:
            List of generated domain names
        """
        if tlds is None:
            tlds = settings.DEFAULT_TLDS
        
        # Normalize TLDs (ensure they start with .)
        tlds = [tld if tld.startswith(".") else f".{tld}" for tld in tlds]
        
        domains = set()
        
        # Generate base combinations
        base_domains = self._generate_base_combinations(keywords, tlds)
        domains.update(base_domains)
        
        # Add prefix variations
        if prefixes:
            prefix_domains = self._add_prefixes(keywords, tlds)
            domains.update(prefix_domains)
        
        # Add suffix variations
        if suffixes:
            suffix_domains = self._add_suffixes(keywords, tlds)
            domains.update(suffix_domains)
        
        # Add hyphen variations
        if hyphen and len(keywords) > 1:
            hyphen_domains = self._add_hyphens(keywords, tlds)
            domains.update(hyphen_domains)
        
        # Add number variations
        if numbers:
            number_domains = self._add_numbers(keywords, tlds)
            domains.update(number_domains)
        
        # Remove duplicates and apply limit
        domains_list = list(domains)
        
        # Sort for consistency
        domains_list.sort()
        
        # Apply limit
        limit_reached = len(domains_list) > self.max_domains
        return domains_list[:self.max_domains]
    
    def _generate_base_combinations(
        self,
        keywords: list[str],
        tlds: list[str]
    ) -> list[str]:
        """Generate simple keyword combinations with TLDs."""
        domains = []
        
        # Single keywords
        for keyword in keywords:
            for tld in tlds:
                domains.append(f"{keyword}{tld}")
        
        # Keyword combinations (2-3 keywords)
        if len(keywords) > 1:
            # All combinations of 2 keywords
            for i, k1 in enumerate(keywords):
                for k2 in keywords[i+1:]:
                    for tld in tlds:
                        domains.append(f"{k1}{k2}{tld}")
                        domains.append(f"{k2}{k1}{tld}")
            
            # All keywords together
            if len(keywords) <= 3:
                combined = "".join(keywords)
                for tld in tlds:
                    domains.append(f"{combined}{tld}")
        
        return domains
    
    def _add_prefixes(
        self,
        keywords: list[str],
        tlds: list[str]
    ) -> list[str]:
        """Add prefixes to keyword combinations."""
        domains = []
        
        # Get base combinations (first keyword or combined)
        bases = self._get_base_names(keywords)
        
        for prefix in self.PREFIXES:
            for base in bases:
                for tld in tlds:
                    domains.append(f"{prefix}{base}{tld}")
        
        return domains
    
    def _add_suffixes(
        self,
        keywords: list[str],
        tlds: list[str]
    ) -> list[str]:
        """Add suffixes to keyword combinations."""
        domains = []
        
        # Get base combinations
        bases = self._get_base_names(keywords)
        
        for suffix in self.SUFFIXES:
            for base in bases:
                for tld in tlds:
                    domains.append(f"{base}{suffix}{tld}")
        
        return domains
    
    def _add_hyphens(
        self,
        keywords: list[str],
        tlds: list[str]
    ) -> list[str]:
        """Add hyphen variations between keywords."""
        domains = []
        
        if len(keywords) < 2:
            return domains
        
        # Hyphen between all keywords
        hyphenated = "-".join(keywords)
        for tld in tlds:
            domains.append(f"{hyphenated}{tld}")
        
        # Hyphen between pairs
        for i in range(len(keywords) - 1):
            pair = f"{keywords[i]}-{keywords[i+1]}"
            for tld in tlds:
                domains.append(f"{pair}{tld}")
        
        return domains
    
    def _add_numbers(
        self,
        keywords: list[str],
        tlds: list[str]
    ) -> list[str]:
        """Add number variations."""
        domains = []
        
        bases = self._get_base_names(keywords)
        
        for number in self.NUMBERS:
            for base in bases:
                for tld in tlds:
                    # Suffix numbers
                    domains.append(f"{base}{number}{tld}")
                    # Prefix numbers
                    domains.append(f"{number}{base}{tld}")
        
        return domains
    
    def _get_base_names(self, keywords: list[str]) -> list[str]:
        """Get base name combinations from keywords."""
        bases = []
        
        # Individual keywords
        bases.extend(keywords[:3])  # Limit to first 3
        
        # Combined (if 2-3 keywords)
        if 2 <= len(keywords) <= 3:
            bases.append("".join(keywords))
        
        return bases
    
    def generate_with_count(
        self,
        keywords: list[str],
        tlds: Optional[list[str]] = None,
        options: Optional[dict] = None
    ) -> tuple[list[str], bool]:
        """
        Generate domains and return with count info.
        
        Returns:
            Tuple of (domains, limit_reached)
        """
        if options is None:
            options = {}
        
        domains = self.generate(
            keywords=keywords,
            tlds=tlds,
            prefixes=options.get("prefixes", True),
            suffixes=options.get("suffixes", True),
            hyphen=options.get("hyphen", True),
            numbers=options.get("numbers", False)
        )
        
        # Check if we hit the limit
        # (simplified - in real scenario would check before limiting)
        limit_reached = len(domains) >= self.max_domains
        
        return domains, limit_reached
