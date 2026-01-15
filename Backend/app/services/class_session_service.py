from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from datetime import datetime

# Repositories
from app.repositories.class_session_repository import ClassSessionRepository
from app.repositories.trainer_repository import TrainerRepository

# Schemas
from app.schemas.class_session_schema import ClassSessionCreate, ClassSessionUpdate, ClassSessionResponse

# Exceptions
from app.exceptions.exceptions import (
    ResourceNotFoundException,  # For class not found
    UserIsNotExistException,  # For trainer not found
    BusinessRuleException,  # For logical errors (time)
    DatabaseErrorException
)


class ClassSessionService:
    def __init__(self, db: Session):
        self.db = db
        self.class_repo = ClassSessionRepository(db)
        self.trainer_repo = TrainerRepository(db)

    # =========================================================================
    # Logic 1: Schedule a New Class
    # =========================================================================
    def create_class_session(self, session_data: ClassSessionCreate) -> ClassSessionResponse:
        """
        Creates a new class in the schedule.
        Validates time logic and trainer existence.
        """
        # 1. Validate Time Logic
        # We cannot end a class before it starts
        if session_data.start_time >= session_data.end_time:
            raise BusinessRuleException("End time must be after start time.")

        # We cannot schedule classes in the past
        if session_data.start_time < datetime.now():
            raise BusinessRuleException("Cannot schedule a class in the past.")

        # 2. Validate Trainer Existence
        trainer = self.trainer_repo.get_by_id(session_data.trainer_id)
        if not trainer:
            raise UserIsNotExistException(f"Trainer ID {session_data.trainer_id} not found.")

        # 3. Create via Repository
        try:
            # The model automatically sets status="SCHEDULED"
            new_class = self.class_repo.create(session_data)
            return new_class

        except SQLAlchemyError as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Database error creating class: {str(e)}")

    # =========================================================================
    # Logic 2: Get Class Details
    # =========================================================================
    def get_session_by_id(self, session_id: int) -> ClassSessionResponse:
        session = self.class_repo.get_by_id(session_id)
        if not session:
            raise ResourceNotFoundException(f"Class session {session_id} not found.")
        return session

    def get_upcoming_classes(self, limit: int = 10) -> List[ClassSessionResponse]:
        """
        Returns future classes (useful for the homepage/dashboard).
        """
        return self.class_repo.get_upcoming_classes(limit)

    def get_weekly_schedule(self, start_date: datetime, end_date: datetime) -> List[ClassSessionResponse]:
        """
        Returns all classes within a specific date range (Calendar View).
        """
        return self.class_repo.get_by_date_range(start_date, end_date)

    # =========================================================================
    # Logic 3: Cancel or Update Class
    # =========================================================================
    def cancel_class_session(self, session_id: int):
        """
        Changes the status of a class to 'CANCELLED'.
        """
        session = self.class_repo.get_by_id(session_id)
        if not session:
            raise ResourceNotFoundException("Class session not found.")

        try:
            # We use the update method to change the status
            return self.class_repo.update(session, {"status": "CANCELLED"})
        except Exception as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Failed to cancel class: {str(e)}")

    def update_class_details(self, session_id: int, update_data: ClassSessionUpdate):
        """
        Updates details like time, capacity, or trainer.
        """
        session = self.class_repo.get_by_id(session_id)
        if not session:
            raise ResourceNotFoundException("Class session not found.")

        # If updating trainer, verify the new trainer exists
        if update_data.trainer_id:
            if not self.trainer_repo.get_by_id(update_data.trainer_id):
                raise UserIsNotExistException("New trainer ID not found.")

        try:
            return self.class_repo.update(session, update_data)
        except Exception as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Failed to update class: {str(e)}")