import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Set up logging
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Fetch the database URL
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing in the .env file! Please check your configuration.")

# Create the SQLAlchemy engine
# pool_pre_ping=True tests the connection for liveness before executing queries
try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    logger.info("Database engine initialized successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database engine: {e}")
    raise

# Create a session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy tables
Base = declarative_base()

def get_db():
    """
    Dependency function to get a database session.
    Useful for FastAPI endpoints when querying structured data.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    # A quick test to verify the connection when running this script directly
    try:
        with engine.connect() as connection:
            print("✅ Successfully connected to the PostgreSQL database!")
    except Exception as e:
        print(f"❌ Failed to connect to the database: {e}")