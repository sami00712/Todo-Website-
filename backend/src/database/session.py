from contextlib import contextmanager
from sqlmodel import Session, create_engine
from ..core.config import settings


engine = create_engine(str(settings.DATABASE_URL))

@contextmanager
def get_session():
    """Get database session"""
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()