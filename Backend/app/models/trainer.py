from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from app.models.user import User  # Inheriting from the base User model


class Trainer(User):

    __tablename__ = "trainers"
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    specialization = Column(String, nullable=True)

    # --- Relationships ---
    class_sessions = relationship("ClassSession", back_populates="trainer")
    created_plans = relationship("WorkoutPlan", back_populates="trainer")