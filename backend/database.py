from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

import os
from dotenv import load_dotenv

load_dotenv()

# Get the absolute path to the backend directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# If running on Vercel, we might want to use /tmp for Any DB writing, 
# though SQLite is still ephemeral.
IS_VERCEL = os.environ.get("VERCEL") == "1"

if IS_VERCEL:
    # Use /tmp for Vercel to allow temp file creation if needed
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////tmp/quantum_tsp.db")
else:
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'quantum_tsp.db')}")

# For SQLite, we need to allow multiple threads to access the same connection
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
