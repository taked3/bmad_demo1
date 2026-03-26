import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Az adatbázis fájl az asztalos_app/ könyvtárban legyen (main.py mellett)
# database.py helye: asztalos_app/db/database.py
# dirname(__file__)       → asztalos_app/db/
# dirname(dirname(...))   → asztalos_app/
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # KÖTELEZŐ: NiceGUI többszálassághoz
    echo=False,
)

Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_session():
    """SQLAlchemy session context manager — commit/rollback/close automatikusan."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
