from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create standard synchronous SQLAlchemy engine with pooling
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True  # Automatically checks connection health before issuing queries
)

# Establish local session class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative base class for models
Base = declarative_base()

# Database Dependency
def get_db():
    """Dependency injector yielding a synchronous DB session.
    Automatically closes the connection upon completion of the API request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
