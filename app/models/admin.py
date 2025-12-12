"""Admin/Authentication models."""

from pydantic import BaseModel, Field


class AdminLogin(BaseModel):
    """Request model for admin login."""
    email: str = Field(..., regex=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """Response model for token generation."""
    access_token: str
    token_type: str = "bearer"
    admin_id: str
    organization_name: str


class AdminRecord(BaseModel):
    """Internal representation of an admin record in the database."""
    _id: str | None = None
    email: str
    organization_name: str
    password_hash: str
