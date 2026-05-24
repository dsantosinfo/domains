"""Tests for Domain Generator Service."""

import pytest
from app.services.generator import DomainGenerator


class TestDomainGenerator:
    """Test cases for DomainGenerator class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.generator = DomainGenerator(max_domains=500)
    
    def test_generate_simple_combination(self):
        """Test basic domain generation with single keyword."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=[".com"]
        )
        assert "test.com" in domains
    
    def test_generate_multiple_keywords(self):
        """Test generation with multiple keywords."""
        domains = self.generator.generate(
            keywords=["energy", "on"],
            tlds=[".com"],
            prefixes=False,
            suffixes=False,
            hyphen=False
        )
        # Should have combinations like energy.com, on.com, energyon.com
        assert any("energy" in d for d in domains)
        assert any("on" in d for d in domains)
    
    def test_generate_with_prefix(self):
        """Test domain generation with prefixes."""
        domains = self.generator.generate(
            keywords=["app"],
            tlds=[".io"],
            prefixes=True,
            suffixes=False,
            hyphen=False
        )
        # Should have prefixed domains like getapp.io, tryapp.io
        assert any(d.startswith("get") for d in domains)
        assert any(d.startswith("try") for d in domains)
        assert any(d.startswith("my") for d in domains)
    
    def test_generate_with_suffix(self):
        """Test domain generation with suffixes."""
        domains = self.generator.generate(
            keywords=["data"],
            tlds=[".com"],
            prefixes=False,
            suffixes=True,
            hyphen=False
        )
        # Should have suffixed domains like dataapp.com, datahub.com
        assert any("app.com" in d or "hub.com" in d for d in domains)
    
    def test_generate_with_hyphen(self):
        """Test domain generation with hyphens."""
        domains = self.generator.generate(
            keywords=["data", "flow"],
            tlds=[".com"],
            prefixes=False,
            suffixes=False,
            hyphen=True
        )
        # Should have hyphenated domain
        assert "data-flow.com" in domains
    
    def test_generate_multiple_tlds(self):
        """Test generation with multiple TLDs."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=[".com", ".io", ".ai"],
            prefixes=False,
            suffixes=False,
            hyphen=False
        )
        assert "test.com" in domains
        assert "test.io" in domains
        assert "test.ai" in domains
    
    def test_deduplication(self):
        """Test that duplicate domains are removed."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=[".com", ".com"],  # Duplicate TLD
            prefixes=False,
            suffixes=False,
            hyphen=False
        )
        # Should only have one test.com
        assert domains.count("test.com") == 1
    
    def test_max_domains_limit(self):
        """Test that max_domains limit is respected."""
        generator = DomainGenerator(max_domains=10)
        domains = generator.generate(
            keywords=["test", "demo", "sample"],
            tlds=[".com", ".io", ".ai"],
            prefixes=True,
            suffixes=True,
            hyphen=True
        )
        assert len(domains) <= 10
    
    def test_generate_with_count(self):
        """Test generate_with_count method."""
        domains, limit_reached = self.generator.generate_with_count(
            keywords=["test"],
            tlds=[".com"],
            options={"prefixes": False, "suffixes": False, "hyphen": False}
        )
        assert isinstance(domains, list)
        assert isinstance(limit_reached, bool)
    
    def test_tld_normalization(self):
        """Test that TLDs are normalized (with or without dot)."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=["com", ".io"],  # Mixed format
            prefixes=False,
            suffixes=False,
            hyphen=False
        )
        assert "test.com" in domains
        assert "test.io" in domains
    
    def test_empty_keywords(self):
        """Test behavior with empty keywords list."""
        # Generator returns empty list for empty keywords
        # Validation is done at API level (Pydantic schema)
        domains = self.generator.generate(
            keywords=[],
            tlds=[".com"]
        )
        assert domains == []
    
    def test_keyword_combinations(self):
        """Test that keyword combinations are generated."""
        domains = self.generator.generate(
            keywords=["cloud", "base"],
            tlds=[".com"],
            prefixes=False,
            suffixes=False,
            hyphen=False
        )
        # Should have combinations
        assert "cloudbase.com" in domains or "basecloud.com" in domains


class TestDomainGeneratorOptions:
    """Test different option combinations."""
    
    def setup_method(self):
        self.generator = DomainGenerator(max_domains=1000)
    
    def test_all_options_disabled(self):
        """Test generation with all options disabled."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=[".com"],
            prefixes=False,
            suffixes=False,
            hyphen=False,
            numbers=False
        )
        # Should only have basic domains
        assert len(domains) > 0
        assert all("-" not in d for d in domains)
    
    def test_all_options_enabled(self):
        """Test generation with all options enabled."""
        domains = self.generator.generate(
            keywords=["test"],
            tlds=[".com"],
            prefixes=True,
            suffixes=True,
            hyphen=False,
            numbers=True
        )
        # Should have many variations
        assert len(domains) > 10
    
    def test_numbers_option(self):
        """Test number variations."""
        generator = DomainGenerator(max_domains=1000)
        domains = generator.generate(
            keywords=["app"],
            tlds=[".com"],
            prefixes=False,
            suffixes=False,
            hyphen=False,
            numbers=True
        )
        # Should have numbered domains
        assert any(any(c.isdigit() for c in d) for d in domains)
