"""Admin service: handles authentication and admin operations."""

from bson import ObjectId

from app.config.settings import settings
from app.db.mongo import get_master_db
from app.utils.security import hash_password, verify_password, create_access_token
from app.models.admin import TokenResponse


class AdminService:
    """Service for admin operations."""
    
    @staticmethod
    async def login(email: str, password: str) -> TokenResponse:
        """
        Authenticate admin and return JWT token.
        
        Args:
            email: Admin email.
            password: Admin plaintext password.
        
        Returns:
            TokenResponse with access_token and metadata.
        
        Raises:
            ValueError: If email or password is invalid.
        """
        db = get_master_db()
        admin_collection = db[settings.admin_collection_name]
        
        # Find admin by email
        admin = await admin_collection.find_one({"email": email})
        
        if not admin:
            raise ValueError("Invalid email or password")
        
        # Verify password
        if not verify_password(password, admin["password_hash"]):
            raise ValueError("Invalid email or password")
        
        # Create token
        token = create_access_token(
            admin_id=str(admin["_id"]),
            organization_name=admin["organization_name"],
        )
        
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            admin_id=str(admin["_id"]),
            organization_name=admin["organization_name"],
        )
    
    @staticmethod
    async def create_admin(
        email: str,
        password: str,
        organization_name: str,
    ) -> str:
        """
        Create a new admin record (called during organization creation).
        
        Args:
            email: Admin email.
            password: Admin plaintext password.
            organization_name: Organization name associated with admin.
        
        Returns:
            The ObjectId of the created admin as string.
        """
        db = get_master_db()
        admin_collection = db[settings.admin_collection_name]
        
        # Check if email already exists
        existing = await admin_collection.find_one({"email": email})
        if existing:
            raise ValueError(f"Admin with email {email} already exists")
        
        # Hash password and insert
        password_hash = hash_password(password)
        
        result = await admin_collection.insert_one({
            "email": email,
            "password_hash": password_hash,
            "organization_name": organization_name,
        })
        
        return str(result.inserted_id)
    
    @staticmethod
    async def update_admin(
        organization_name: str,
        new_email: str | None = None,
        new_password: str | None = None,
    ) -> dict:
        """
        Update admin email and/or password for an organization.
        
        Args:
            organization_name: Organization name.
            new_email: New email (optional).
            new_password: New plaintext password (optional).
        
        Returns:
            Updated admin document.
        
        Raises:
            ValueError: If organization has no admin.
        """
        db = get_master_db()
        admin_collection = db[settings.admin_collection_name]
        
        # Find admin by organization
        admin = await admin_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not admin:
            raise ValueError(f"No admin found for organization {organization_name}")
        
        # Prepare update dict
        update_data = {}
        if new_email:
            # Check if new email is already in use
            existing = await admin_collection.find_one(
                {"email": new_email, "_id": {"$ne": admin["_id"]}}
            )
            if existing:
                raise ValueError(f"Email {new_email} already in use")
            update_data["email"] = new_email
        
        if new_password:
            update_data["password_hash"] = hash_password(new_password)
        
        if not update_data:
            return admin
        
        # Update and return the document
        result = await admin_collection.find_one_and_update(
            {"organization_name": organization_name},
            {"$set": update_data},
            return_document=True,
        )
        
        return result
    
    @staticmethod
    async def delete_admin(organization_name: str) -> None:
        """
        Delete admin record for an organization.
        
        Args:
            organization_name: Organization name.
        """
        db = get_master_db()
        admin_collection = db[settings.admin_collection_name]
        
        await admin_collection.delete_one({"organization_name": organization_name})
    
    @staticmethod
    async def get_admin_by_org(organization_name: str) -> dict | None:
        """
        Retrieve admin record by organization name.
        
        Args:
            organization_name: Organization name.
        
        Returns:
            Admin document or None if not found.
        """
        db = get_master_db()
        admin_collection = db[settings.admin_collection_name]
        return await admin_collection.find_one(
            {"organization_name": organization_name}
        )
