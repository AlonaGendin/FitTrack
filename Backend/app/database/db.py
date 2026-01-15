import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# --- Path Configuration ---
# We calculate the absolute path to ensure the database file is always created
# in the 'Backend' root directory, regardless of where the script is run from.
# __file__ = This file (db.py)
# dirname 1 = app/database
# dirname 2 = app
# dirname 3 = Backend (Root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# The final path: ".../Backend/gym_app.db"
DB_PATH = os.path.join(BASE_DIR, "gym_app.db")

# Connection URL for SQLite
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# --- Engine Setup ---
# check_same_thread=False: REQUIRED for SQLite when working with web frameworks (Flask/FastAPI).
# It allows multiple requests (threads) to interact with the connection simultaneously.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# --- Session Factory ---
# Creates a new database session for each request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- Base Model ---
# All our models (User, Member, etc.) inherit from this class.
Base = declarative_base()

# --- Utility Function ---
# (Optional but recommended) Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()