"""Organization models."""

from typing import Optional
from pydantic import BaseModel, Field


class OrganizationCreate(BaseModel):
    """Request model for creating an organization."""
    organization_name: str = Field(..., min_length=1, max_length=255)
    email: str = Field(..., regex=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(..., min_length=8)


class OrganizationUpdate(BaseModel):
    """Request model for updating an organization."""
    organization_name: str = Field(..., min_length=1, max_length=255)
    email: Optional[str] = Field(None, regex=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: Optional[str] = Field(None, min_length=8)


class OrganizationMetadata(BaseModel):
    """Response model for organization metadata."""
    organization_name: str
    collection_name: str
    admin_email: str
    org_id: str

    class Config:
        """Pydantic config."""
        populate_by_name = True


class OrganizationDelete(BaseModel):
    """Request model for deleting an organization."""
    organization_name: str = Field(..., min_length=1, max_length=255)
    admin_email: str = Field(..., regex=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    admin_password: str = Field(..., min_length=1)


class DeleteSuccess(BaseModel):
    """Response model for successful deletion."""
    message: str
    organization_name: str
