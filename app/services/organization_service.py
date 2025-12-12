"""Organization service: handles organization CRUD operations."""

from bson import ObjectId

from app.config.settings import settings
from app.db.mongo import get_master_db, MongoClient
from app.utils.helpers import sanitize_organization_name
from app.utils.security import verify_password
from app.services.admin_service import AdminService
from app.models.organization import OrganizationMetadata


class OrganizationService:
    """Service for organization management."""
    
    ORGANIZATIONS_COLLECTION = "organizations"
    
    @staticmethod
    async def create_organization(
        organization_name: str,
        email: str,
        password: str,
    ) -> OrganizationMetadata:
        """
        Create a new organization with admin and tenant collection.
        
        Steps:
        1. Create admin in master database.
        2. Create organization metadata in master database.
        3. Create a tenant-specific collection named org_<sanitized_name>.
        4. Seed the tenant collection with an initial document.
        5. Create an index on the tenant collection.
        
        Args:
            organization_name: Name of the organization.
            email: Admin email.
            password: Admin plaintext password.
        
        Returns:
            OrganizationMetadata with the created organization details.
        
        Raises:
            ValueError: If organization already exists or admin creation fails.
        """
        db = get_master_db()
        orgs_collection = db[OrganizationService.ORGANIZATIONS_COLLECTION]
        
        # Check if organization already exists
        existing = await orgs_collection.find_one(
            {"organization_name": organization_name}
        )
        if existing:
            raise ValueError(
                f"Organization '{organization_name}' already exists"
            )
        
        # Create admin
        admin_id = await AdminService.create_admin(
            email=email,
            password=password,
            organization_name=organization_name,
        )
        
        # Generate tenant collection name
        collection_name = sanitize_organization_name(organization_name)
        
        # Insert organization metadata
        org_doc = {
            "organization_name": organization_name,
            "collection_name": collection_name,
            "admin_email": email,
            "admin_id": ObjectId(admin_id),
            "created_at": ObjectId().generation_time,
        }
        
        result = await orgs_collection.insert_one(org_doc)
        org_id = str(result.inserted_id)
        
        # Create tenant collection with seed document
        tenant_db = MongoClient.get_client()[collection_name]
        tenant_collection = tenant_db["data"]
        
        seed_doc = {
            "type": "system",
            "organization_name": organization_name,
            "created_at": ObjectId().generation_time,
        }
        await tenant_collection.insert_one(seed_doc)
        
        # Create an index on the tenant collection (on organization_name for example)
        await tenant_collection.create_index("organization_name")
        
        return OrganizationMetadata(
            organization_name=organization_name,
            collection_name=collection_name,
            admin_email=email,
            org_id=org_id,
        )
    
    @staticmethod
    async def get_organization(organization_name: str) -> OrganizationMetadata:
        """
        Retrieve organization metadata.
        
        Args:
            organization_name: Name of the organization.
        
        Returns:
            OrganizationMetadata.
        
        Raises:
            ValueError: If organization not found.
        """
        db = get_master_db()
        orgs_collection = db[OrganizationService.ORGANIZATIONS_COLLECTION]
        
        org = await orgs_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not org:
            raise ValueError(
                f"Organization '{organization_name}' not found"
            )
        
        return OrganizationMetadata(
            organization_name=org["organization_name"],
            collection_name=org["collection_name"],
            admin_email=org["admin_email"],
            org_id=str(org["_id"]),
        )
    
    @staticmethod
    async def update_organization(
        organization_name: str,
        new_email: str | None = None,
        new_password: str | None = None,
    ) -> OrganizationMetadata:
        """
        Update organization admin credentials.
        
        Note: This does NOT rename the collection or migrate data.
        Collection renaming would require a separate migration process.
        
        Args:
            organization_name: Name of the organization.
            new_email: New admin email (optional).
            new_password: New admin plaintext password (optional).
        
        Returns:
            Updated OrganizationMetadata.
        
        Raises:
            ValueError: If organization or admin not found.
        """
        db = get_master_db()
        orgs_collection = db[OrganizationService.ORGANIZATIONS_COLLECTION]
        
        # Get current organization
        org = await orgs_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not org:
            raise ValueError(
                f"Organization '{organization_name}' not found"
            )
        
        # Update admin credentials
        updated_admin = await AdminService.update_admin(
            organization_name=organization_name,
            new_email=new_email,
            new_password=new_password,
        )
        
        # Update organization metadata if email changed
        update_data = {}
        if new_email:
            update_data["admin_email"] = new_email
        
        if update_data:
            await orgs_collection.update_one(
                {"organization_name": organization_name},
                {"$set": update_data},
            )
        
        return OrganizationMetadata(
            organization_name=org["organization_name"],
            collection_name=org["collection_name"],
            admin_email=new_email or org["admin_email"],
            org_id=str(org["_id"]),
        )
    
    @staticmethod
    async def delete_organization(
        organization_name: str,
        admin_email: str,
        admin_password: str,
    ) -> dict:
        """
        Delete an organization (requires admin authentication).
        
        Steps:
        1. Authenticate admin credentials.
        2. Drop the tenant collection.
        3. Delete the admin record.
        4. Delete the organization metadata.
        
        Args:
            organization_name: Name of the organization.
            admin_email: Admin email (for authentication).
            admin_password: Admin plaintext password (for authentication).
        
        Returns:
            Success message dict.
        
        Raises:
            ValueError: If organization not found, credentials invalid, or deletion fails.
        """
        db = get_master_db()
        orgs_collection = db[OrganizationService.ORGANIZATIONS_COLLECTION]
        
        # Get organization
        org = await orgs_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not org:
            raise ValueError(
                f"Organization '{organization_name}' not found"
            )
        
        # Authenticate admin
        admin = await AdminService.get_admin_by_org(organization_name)
        
        if not admin or admin["email"] != admin_email:
            raise ValueError("Invalid admin credentials")
        
        if not verify_password(admin_password, admin["password_hash"]):
            raise ValueError("Invalid admin credentials")
        
        # Drop tenant collection
        tenant_db = MongoClient.get_client()[org["collection_name"]]
        await tenant_db.drop_collection("data")
        
        # Delete admin
        await AdminService.delete_admin(organization_name)
        
        # Delete organization metadata
        await orgs_collection.delete_one(
            {"organization_name": organization_name}
        )
        
        return {
            "message": f"Organization '{organization_name}' deleted successfully",
            "organization_name": organization_name,
        }
