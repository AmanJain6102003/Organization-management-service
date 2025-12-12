"""Database index initialization."""

from app.config.settings import settings
from app.db.mongo import get_master_db


async def init_indexes() -> None:
    """
    Initialize indexes on the master database collections.
    
    This should be called during application startup to ensure
    that indexes are created for optimal query performance.
    """
    db = get_master_db()
    
    # Create unique index on admin email
    admin_collection = db[settings.admin_collection_name]
    await admin_collection.create_index("email", unique=True)
    await admin_collection.create_index("organization_name", unique=True)
    
    print("✓ Indexes created on admin collection")
    
    # Create unique index on organization name
    orgs_collection = db["organizations"]
    await orgs_collection.create_index("organization_name", unique=True)
    
    print("✓ Indexes created on organizations collection")
