"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.mongo import MongoClient
from app.startup.init_indexes import init_indexes
from app.routes import organization_routes, admin_routes


# Create FastAPI application
app = FastAPI(
    title="Organization Management Service",
    description="Backend service for managing organizations, admins, and authentication.",
    version="1.0.0",
)

# Add CORS middleware for development (adjust for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(organization_routes.router)
app.include_router(admin_routes.router)


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize database connection and create indexes on startup."""
    await MongoClient.connect()
    await init_indexes()
    print("✓ Application started successfully")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Close database connection on shutdown."""
    await MongoClient.disconnect()
    print("✓ Application shut down successfully")


@app.get("/health", tags=["health"])
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "ok", "service": "Organization Management Service"}
