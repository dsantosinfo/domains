"""Tests for Authentication and Security."""

import pytest
from app.core.security import get_password_hash, verify_password, create_access_token, decode_access_token
import uuid


class TestSecurity:
    """Test security utilities."""
    
    def test_password_hashing(self):
        """Test password hashing and verification."""
        password = "securepassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert verify_password(password, hashed)
        assert not verify_password("wrongpassword", hashed)
    
    def test_different_hashes(self):
        """Test that same password produces different hashes."""
        password = "samepassword"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2  # Bcrypt uses salt
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)
    
    def test_token_creation(self):
        """Test JWT token creation."""
        user_id = uuid.uuid4()
        token = create_access_token(subject=user_id)
        
        assert token is not None
        assert len(token) > 50
        assert "." in token  # JWT has 3 parts separated by .
    
    def test_token_decoding(self):
        """Test JWT token decoding."""
        user_id = uuid.uuid4()
        token = create_access_token(subject=user_id)
        
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access_token"
        assert "exp" in payload
        assert "iat" in payload
    
    def test_invalid_token(self):
        """Test invalid token decoding."""
        result = decode_access_token("invalid.token.here")
        assert result is None
    
    def test_token_with_extra_claims(self):
        """Test token creation with extra claims."""
        user_id = uuid.uuid4()
        token = create_access_token(
            subject=user_id,
            extra_claims={"plan": "pro", "email": "user@example.com"}
        )
        
        payload = decode_access_token(token)
        assert payload["plan"] == "pro"
        assert payload["email"] == "user@example.com"


class TestUserModel:
    """Test User model."""
    
    def test_user_repr(self):
        """Test user string representation."""
        from app.models.user import User, PlanType
        
        user = User(
            email="test@example.com",
            password_hash="hashed",
            plan=PlanType.FREE
        )
        
        repr_str = repr(user)
        assert "test@example.com" in repr_str
        assert "free" in repr_str.lower()
    
    def test_user_to_dict(self):
        """Test user to dictionary conversion."""
        from app.models.user import User, PlanType
        
        user = User(
            email="test@example.com",
            password_hash="hashed",
            plan=PlanType.PRO,
            is_active=True
        )
        
        user_dict = user.to_dict()
        assert user_dict["email"] == "test@example.com"
        assert user_dict["plan"] == "pro"
        assert "password_hash" not in user_dict  # Should not expose password
