from sqlmodel import SQLModel, create_engine
from .models.user import User
from .models.task import Task
from .models.conversation import Conversation, Message
from .core.config import settings


def init_db():
    """Initialize the database with all tables"""
    engine = create_engine(str(settings.DATABASE_URL))

    # Create all tables
    SQLModel.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    init_db()