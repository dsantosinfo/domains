"""Pytest configuration."""

import pytest
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Pytest-asyncio config
pytest_plugins = ('pytest_asyncio',)


@pytest.fixture
def sample_keywords():
    """Sample keywords for testing."""
    return ["energy", "on", "power"]


@pytest.fixture
def sample_tlds():
    """Sample TLDs for testing."""
    return [".com", ".io", ".ai"]
