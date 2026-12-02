from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

# 1. Create the SQLAlchemy Engine
# Think of 'engine' as the main bridge/connection pool to your PostgreSQL database.
# It reads the connection URL (e.g., postgresql+psycopg://user:pass@localhost:5432/db) from settings.
engine = create_engine(settings.database_url)

# 2. Create a Session Factory
# 'SessionLocal' is NOT a database connection itself—it is a factory (template) that generates
# fresh, independent database sessions whenever your app needs to run queries.
SessionLocal = sessionmaker(bind=engine)


# 3. Define the Base Class for ORM Models
# All your database table classes (like Document and DocumentChunk in models.py) will inherit from 'Base'.
# This lets SQLAlchemy track your Python classes and map them to actual SQL tables.
# Without (Base), they would just be normal Python classes—SQLAlchemy wouldn't know they represent database tables 
# and wouldn't create them when Base.metadata.create_all() runs.
class Base(DeclarativeBase):
    pass


# 4. Dependency Helper to Provide & Clean Up Sessions (Used in FastAPI routes)
def get_db():
    # Open a new database session for an incoming request
    db = SessionLocal()
    try:
        # 'yield' pauses the function and hands the active session to your API route to run queries
        yield db
    finally:
        # Once the API route finishes (even if an error happens), always close the session
        # so connections don't leak or stay stuck open.
        #If you forgot db.close(), every request would check out one of the 15 connections and never put it 
        # back—locking up your entire app after just 15 requests!
        db.close()


# 5. Initialize the Database on App Startup
def init_db():
    # Import models here so Python registers all table classes onto 'Base.metadata' before creating them
    from app.db import models  # noqa: F401 — ensures models are registered

    # Open a direct connection to enable the 'pgvector' extension in PostgreSQL
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()  # Save the extension change permanently

    # Automatically run 'CREATE TABLE IF NOT EXISTS' in PostgreSQL for every model inheriting from Base
    Base.metadata.create_all(bind=engine)
