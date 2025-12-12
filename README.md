# Organization Management Service

A FastAPI-based backend service for managing organizations, admins, and authentication. Built with Motor (async MongoDB driver), Pydantic for validation, and JWT for token-based authentication.

## Features

- **Organization Management**: Create, read, update, and delete organizations
- **Multi-tenant Architecture**: Each organization gets its own MongoDB collection
- **Admin Authentication**: JWT-based login with bcrypt password hashing
- **Async/Await**: Built on FastAPI and Motor for high performance
- **Docker Support**: Ready-to-run Docker and docker-compose configurations

## Prerequisites

- Python 3.10 or higher
- MongoDB 4.4 or higher
- Docker and Docker Compose (optional, for containerized deployment)

## Installation

### Local Setup

1. **Clone or download the project:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your settings:
   - `MONGO_URI`: MongoDB connection string (default: `mongodb://localhost:27017`)
   - `JWT_SECRET`: Change this to a strong secret in production
   - `ACCESS_TOKEN_EXPIRE_SECONDS`: Token expiration time in seconds

5. **Ensure MongoDB is running:**
   ```bash
   # If using local MongoDB service, ensure it's running
   # Or start with Docker:
   docker run -d -p 27017:27017 mongo:5.0
   ```

6. **Start the application:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

The server will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with docker-compose:**
   ```bash
   docker-compose up --build
   ```

   This will:
   - Start MongoDB on port 27017
   - Start the FastAPI app on port 8000
   - Automatically handle all dependencies

2. **Access the application:**
   - API: `http://localhost:8000`
   - Health check: `http://localhost:8000/health`

3. **Shut down:**
   ```bash
   docker-compose down
   ```

## API Endpoints

### Organization Management

#### 1. Create Organization
**POST** `/org/create`

Create a new organization with admin credentials.

```bash
curl -X POST "http://localhost:8000/org/create" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "AcmeCorp",
    "email": "admin@acme.com",
    "password": "StrongPass123"
  }'
```

**Response (201 Created):**
```json
{
  "organization_name": "AcmeCorp",
  "collection_name": "org_acmecorp",
  "admin_email": "admin@acme.com",
  "org_id": "507f1f77bcf86cd799439011"
}
```

#### 2. Get Organization
**GET** `/org/get?organization_name=<name>`

Retrieve organization metadata.

```bash
curl "http://localhost:8000/org/get?organization_name=AcmeCorp"
```

**Response (200 OK):**
```json
{
  "organization_name": "AcmeCorp",
  "collection_name": "org_acmecorp",
  "admin_email": "admin@acme.com",
  "org_id": "507f1f77bcf86cd799439011"
}
```

#### 3. Update Organization
**PUT** `/org/update`

Update admin email and/or password for an organization.

```bash
curl -X PUT "http://localhost:8000/org/update" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "AcmeCorp",
    "email": "newadmin@acme.com",
    "password": "NewPass123"
  }'
```

**Response (200 OK):**
```json
{
  "organization_name": "AcmeCorp",
  "collection_name": "org_acmecorp",
  "admin_email": "newadmin@acme.com",
  "org_id": "507f1f77bcf86cd799439011"
}
```

**Note:** Only email and/or password can be updated. Organization renaming requires a separate migration process (not implemented in this endpoint).

#### 4. Delete Organization
**DELETE** `/org/delete`

Delete an organization (requires admin authentication).

```bash
curl -X DELETE "http://localhost:8000/org/delete" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "AcmeCorp",
    "admin_email": "newadmin@acme.com",
    "admin_password": "NewPass123"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Organization 'AcmeCorp' deleted successfully",
  "organization_name": "AcmeCorp"
}
```

### Authentication

#### Admin Login
**POST** `/admin/login`

Authenticate an admin and receive a JWT token.

```bash
curl -X POST "http://localhost:8000/admin/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@acme.com",
    "password": "StrongPass123"
  }'
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "admin_id": "507f1f77bcf86cd799439011",
  "organization_name": "AcmeCorp"
}
```

### Health Check

**GET** `/health`

Check if the service is running.

```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "ok",
  "service": "Organization Management Service"
}
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application entry point
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py              # Configuration from .env
│   ├── db/
│   │   ├── __init__.py
│   │   └── mongo.py                 # MongoDB connection management
│   ├── models/
│   │   ├── __init__.py
│   │   ├── organization.py          # Organization request/response models
│   │   └── admin.py                 # Admin request/response models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── organization_service.py  # Organization business logic
│   │   └── admin_service.py         # Admin business logic
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── organization_routes.py   # Organization endpoints
│   │   └── admin_routes.py          # Admin endpoints
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── helpers.py               # Utility functions
│   │   └── security.py              # Password hashing and JWT
│   └── startup/
│       ├── __init__.py
│       └── init_indexes.py          # Database index initialization
├── Dockerfile                        # Container image definition
├── docker-compose.yml               # Multi-container orchestration
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
└── README.md                        # This file
```

## Architecture & Design

### Multi-tenant Architecture
- **Master Database**: Stores organization metadata and admin credentials
- **Tenant Collections**: Each organization gets a dedicated MongoDB collection (`org_<sanitized_name>`)
- **Isolation**: Data is isolated per tenant by collection

### Service Layer
- **OrganizationService**: Handles organization CRUD operations
- **AdminService**: Manages admin records and authentication
- Clean separation between routes (API) and services (business logic)

### Security
- **Password Hashing**: bcrypt via passlib for secure password storage
- **JWT Tokens**: PyJWT for stateless authentication
- **Input Validation**: Pydantic models enforce schema and constraints

### Async/Await
- **Motor**: Async MongoDB driver for non-blocking I/O
- **FastAPI**: Native async/await support for high concurrency

## Environment Configuration

Edit `.env` to customize settings:

```env
# MongoDB Configuration
MONGO_URI=mongodb://localhost:27017

# Database Names
MASTER_DB_NAME=organization_master
ADMIN_COLLECTION_NAME=admins

# JWT Configuration
JWT_SECRET=your-super-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_SECONDS=3600

# App Configuration
APP_ENV=development
```

## Important Security Notes

⚠️ **Production Checklist:**

1. **JWT_SECRET**: Change the default `JWT_SECRET` to a strong, randomly generated secret:
   ```python
   import secrets
   secrets.token_urlsafe(32)
   ```

2. **HTTPS**: Always use HTTPS in production. Use a reverse proxy like Nginx with TLS/SSL.

3. **Environment Variables**: Never commit `.env` to version control. Use a secure secrets management system (AWS Secrets Manager, Azure Key Vault, etc.).

4. **MongoDB Authentication**: Enable MongoDB authentication in production:
   ```env
   MONGO_URI=mongodb://username:password@host:27017
   ```

5. **CORS**: Restrict `allow_origins` in `app/main.py` to specific domains instead of `"*"`.

6. **Rate Limiting**: Implement rate limiting on endpoints to prevent abuse.

## Known Limitations & Extensions

### Organization Renaming
The current implementation does **not** support renaming organizations or migrating tenant collections. To implement this:

1. Create a migration script that:
   - Creates a new collection with the new name
   - Copies all data from the old collection
   - Updates organization metadata
   - Drops the old collection

2. Consider using a background job queue (Celery) for long-running migrations.

### Multi-admin Support
Currently, each organization has a single admin. To support multiple admins:

1. Change the admin storage to allow multiple records per organization
2. Update the admin service to handle multiple admins
3. Add role-based access control (RBAC)

## Running Tests

Create a test file `test_api.py`:

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```

Run tests:
```bash
pytest test_api.py -v
```

## Troubleshooting

### MongoDB Connection Error
```
RuntimeError: MongoDB client not initialized
```
**Solution**: Ensure MongoDB is running and `MONGO_URI` is correct.

### Port Already in Use
```
Address already in use
```
**Solution**: Change the port:
```bash
uvicorn app.main:app --port 8001
```

### Docker Image Build Fails
**Solution**: Ensure you're in the `backend/` directory and `requirements.txt` exists.

### Duplicate Key Error
```
E11000 duplicate key error
```
**Solution**: Clear the database or use unique values for organization_name and email.

## License

This project is provided as-is for educational and assignment purposes.

## Support

For issues or questions, refer to:
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Motor Documentation](https://motor.readthedocs.io/)
- [PyJWT Documentation](https://pyjwt.readthedocs.io/)
- [Passlib Documentation](https://passlib.readthedocs.io/)
#   O r g a n i z a t i o n - m a n a g e m e n t - s e r v i c e  
 