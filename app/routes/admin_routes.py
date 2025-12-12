"""Admin authentication routes."""

from fastapi import APIRouter, HTTPException, status

from app.models.admin import AdminLogin, TokenResponse
from app.services.admin_service import AdminService


router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/login", response_model=TokenResponse)
async def login(request: AdminLogin) -> TokenResponse:
    """
    Authenticate admin and return JWT access token.
    
    Args:
        request: Admin credentials (email, password).
    
    Returns:
        TokenResponse with access_token, token_type, admin_id, and organization_name.
    """
    try:
        return await AdminService.login(
            email=request.email,
            password=request.password,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
