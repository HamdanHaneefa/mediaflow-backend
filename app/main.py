from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

from app.core.database import engine, Base
from app.models.crm import Contact, Project, Task, Lead, Quotation, User, ActivityLog
from app.core.database import SessionLocal
from app.core.security import get_password_hash

# Automatically initialize database schema tables
Base.metadata.create_all(bind=engine)

def seed_admin_user():
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.email == "test").first()
        if not admin_user:
            admin_user = User(
                email="test",
                hashed_password=get_password_hash("test"), # Default password, must change
                full_name="Test User",
                system_role="admin",
                job_title="Tester",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("Default admin user created: test / test")
    except Exception as e:
        print(f"Error seeding admin user: {e}")
    finally:
        db.close()

seed_admin_user()

# Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",  # Swagger UI path
    redoc_url="/redoc"  # ReDoc path
)

# Configure CORS Middleware
# Allows the Next.js frontend to securely access backend endpoints
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

from app.api.v1.api import api_router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Basic Health Check Endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """Simple synchronous health check to verify backend operational status."""
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": "1.0.0"
    }

# Entrypoint test runner
if __name__ == "__main__":
    import uvicorn
    # In production, uvicorn is invoked via CLI. This block is for direct script execution.
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
