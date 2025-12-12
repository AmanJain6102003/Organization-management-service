"""MongoDB connection and client management."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config.settings import settings


class MongoClient:
    """Singleton MongoDB client wrapper for async operations."""
    
    client: AsyncIOMotorClient | None = None
    
    @classmethod
    async def connect(cls) -> None:
        """Initialize MongoDB connection."""
        if cls.client is None:
            cls.client = AsyncIOMotorClient(settings.mongo_uri)
            # Test the connection
            await cls.client.admin.command("ping")
            print("✓ MongoDB connected successfully")
    
    @classmethod
    async def disconnect(cls) -> None:
        """Close MongoDB connection."""
        if cls.client is not None:
            cls.client.close()
            cls.client = None
            print("✓ MongoDB disconnected")
    
    @classmethod
    def get_client(cls) -> AsyncIOMotorClient:
        """Get the MongoDB client instance."""
        if cls.client is None:
            raise RuntimeError("MongoDB client not initialized. Call connect() first.")
        return cls.client
    
    @classmethod
    def get_database(cls, db_name: str) -> AsyncIOMotorDatabase:
        """Get a specific database instance."""
        client = cls.get_client()
        return client[db_name]


# Convenience functions for common database access
def get_master_db() -> AsyncIOMotorDatabase:
    """Get the master organization database."""
    return MongoClient.get_database(settings.master_db_name)
