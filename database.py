from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

engine = create_engine(
    "sqlite:///library_management.db",
    echo=False
)

class Base(DeclarativeBase):
    pass