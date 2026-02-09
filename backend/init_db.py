#!/usr/bin/env python3
"""
Database initialization script for the Todo app
"""

from sqlmodel import SQLModel, create_engine
import src.models.user
import src.models.task
from src.core.config import settings

def init_db():
    print("Initializing database...")

    # Create engine
    engine = create_engine(settings.DATABASE_URL)

    # Create all tables
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()