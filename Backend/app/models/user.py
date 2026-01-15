from sqlalchemy import Column, Integer, String
from app.database.db import Base


class User(Base):

    __abstract__ = True  # Tells SQLAlchemy not to create a specific table for this class
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)

    def __repr__(self):

        return f"<{self.__class__.__name__}(id={self.id}, email={self.email})>"