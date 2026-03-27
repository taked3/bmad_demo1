import os
import sys
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def _get_app_dir() -> str:
    """Fejlesztői és csomagolt (PyInstaller) módban egyaránt az .exe/.py melletti mappát adja vissza."""
    if getattr(sys, 'frozen', False):
        # PyInstaller standalone .exe futtatás: az .exe melletti könyvtár
        return os.path.dirname(sys.executable)
    # Fejlesztői futtatás: database.py helye asztalos_app/db/ → asztalos_app/
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


_APP_DIR = _get_app_dir()
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # KÖTELEZŐ: NiceGUI többszálassághoz
    echo=False,
)

Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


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
