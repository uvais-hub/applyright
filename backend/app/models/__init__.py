"""Database models."""

from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

from app.models.user import User
from app.models.resume import Resume

__all__ = ["User", "Resume", "Base"]
