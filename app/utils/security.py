"""Security utilities: password hashing and JWT token handling."""

import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

from app.config.settings import settings


# Configure bcrypt password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    admin_id: str,
    organization_name: str,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a JWT access token with admin_id and organization_name claims.
    
    Args:
        admin_id: The ObjectId of the admin as string.
        organization_name: The organization name.
        expires_delta: Optional custom expiration delta. Defaults to ACCESS_TOKEN_EXPIRE_SECONDS.
    
    Returns:
        Encoded JWT token as string.
    """
    if expires_delta is None:
        expires_delta = timedelta(seconds=settings.access_token_expire_seconds)
    
    expire = datetime.utcnow() + expires_delta
    
    payload = {
        "admin_id": admin_id,
        "organization_name": organization_name,
        "exp": expire,
    }
    
    encoded_jwt = jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm="HS256",
    )
    
    return encoded_jwt
