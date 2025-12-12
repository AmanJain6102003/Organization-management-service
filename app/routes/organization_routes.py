"""Organization API routes."""

from fastapi import APIRouter, HTTPException, status

from app.models.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationMetadata,
    OrganizationDelete,
    DeleteSuccess,
)
from app.services.organization_service import OrganizationService


router = APIRouter(prefix="/org", tags=["organizations"])


@router.post("/create", response_model=OrganizationMetadata, status_code=201)
async def create_organization(request: OrganizationCreate) -> OrganizationMetadata:
    """
    Create a new organization with admin and tenant collection.
    
    Returns:
        Organization metadata (organization_name, collection_name, admin_email, org_id).
    """
    try:
        return await OrganizationService.create_organization(
            organization_name=request.organization_name,
            email=request.email,
            password=request.password,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.get("/get", response_model=OrganizationMetadata)
async def get_organization(organization_name: str) -> OrganizationMetadata:
    """
    Retrieve organization metadata by name.
    
    Args:
        organization_name: Name of the organization (query parameter).
    
    Returns:
        Organization metadata.
    """
    try:
        return await OrganizationService.get_organization(organization_name)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.put("/update", response_model=OrganizationMetadata)
async def update_organization(request: OrganizationUpdate) -> OrganizationMetadata:
    """
    Update organization admin credentials (email and/or password).
    
    Note: Does not support renaming the organization or migrating collection.
    
    Returns:
        Updated organization metadata.
    """
    try:
        return await OrganizationService.update_organization(
            organization_name=request.organization_name,
            new_email=request.email,
            new_password=request.password,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@router.delete("/delete", response_model=DeleteSuccess)
async def delete_organization(request: OrganizationDelete) -> DeleteSuccess:
    """
    Delete an organization (requires admin authentication).
    
    Performs the following:
    - Validates admin credentials.
    - Drops the tenant collection.
    - Deletes the admin record.
    - Deletes the organization metadata.
    
    Returns:
        Success message with organization_name.
    """
    try:
        result = await OrganizationService.delete_organization(
            organization_name=request.organization_name,
            admin_email=request.admin_email,
            admin_password=request.admin_password,
        )
        return DeleteSuccess(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
