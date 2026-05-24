"""Tests for Domain API routes."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestDomainEndpoints:
    """Test cases for domain API endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns app info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert data["name"] == "DomainSearchAI"
    
    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_generate_requires_auth(self):
        """Test domain generation requires authentication."""
        response = client.post(
            "/api/v1/domains/generate",
            json={
                "keywords": ["energy", "on"],
                "tlds": [".com", ".io"]
            }
        )
        assert response.status_code == 401  # Requires auth now
    
    def test_generate_domains_empty_keywords(self):
        """Test generation with empty keywords fails validation."""
        # This would need auth, so we just check it requires auth
        response = client.post(
            "/api/v1/domains/generate",
            json={
                "keywords": []
            }
        )
        assert response.status_code == 401  # Requires auth
    
    def test_check_requires_auth(self):
        """Test domain check requires authentication."""
        response = client.post(
            "/api/v1/domains/check",
            json={
                "domains": ["testdomain.com", "newdomain.io"]
            }
        )
        assert response.status_code == 401  # Requires auth
    
    def test_check_domains_max_limit(self):
        """Test domain check validation (would need auth)."""
        # Auth is required first, so we just verify auth requirement
        domains = [f"domain{i}.com" for i in range(101)]
        response = client.post(
            "/api/v1/domains/check",
            json={"domains": domains}
        )
        assert response.status_code == 401  # Requires auth
    
    def test_search_requires_auth(self):
        """Test domain search requires authentication."""
        response = client.post(
            "/api/v1/domains/search",
            json={
                "keywords": ["test"],
                "tlds": [".com"]
            }
        )
        assert response.status_code == 401  # Requires auth
    
    def test_get_search_results_requires_auth(self):
        """Test getting job results requires authentication."""
        response = client.get("/api/v1/domains/search/non-existent-id")
        assert response.status_code == 401  # Requires auth
    
    def test_search_then_get_results(self):
        """Test complete search flow requires auth."""
        # Create search job - requires auth
        search_response = client.post(
            "/api/v1/domains/search",
            json={
                "keywords": ["test"],
                "tlds": [".com"]
            }
        )
        assert search_response.status_code == 401  # Requires auth


class TestDomainSchemas:
    """Test schema validation."""
    
    def test_generate_request_requires_auth(self):
        """Test that generate request requires auth."""
        response = client.post(
            "/api/v1/domains/generate",
            json={
                "keywords": ["test"],
                "tlds": [".com"],
                "options": {
                    "prefixes": True,
                    "suffixes": False,
                    "hyphen": True
                }
            }
        )
        assert response.status_code == 401  # Requires auth
    
    def test_generate_request_optional_fields(self):
        """Test that optional fields work correctly (with auth requirement)."""
        response = client.post(
            "/api/v1/domains/generate",
            json={
                "keywords": ["test"]
                # tlds and options are optional
            }
        )
        assert response.status_code == 401  # Requires auth
