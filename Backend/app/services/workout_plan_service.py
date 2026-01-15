from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List

# Repositories
from app.repositories.workout_plan_repository import WorkoutPlanRepository
from app.repositories.member_repository import MemberRepository
from app.repositories.trainer_repository import TrainerRepository

# Schemas
from app.schemas.workout_plan_schema import WorkoutPlanCreate, WorkoutPlanUpdate, WorkoutPlanResponse

# Exceptions
from app.exceptions.exceptions import (
    ResourceNotFoundException,
    MemberNotFoundException,
    UserIsNotExistException,  # For Trainer validation
    DatabaseErrorException
)


class WorkoutPlanService:
    def __init__(self, db: Session):
        self.db = db
        self.plan_repo = WorkoutPlanRepository(db)
        self.member_repo = MemberRepository(db)
        self.trainer_repo = TrainerRepository(db)

    # =========================================================================
    # Logic 1: Create Workout Plan (With Archiving)
    # =========================================================================
    def create_workout_plan(self, plan_data: WorkoutPlanCreate) -> WorkoutPlanResponse:
        """
        Creates a new workout plan container.
        Critically: It archives any existing active plans for this member first.
        """
        # 1. Validate Member
        if not self.member_repo.get_by_id(plan_data.member_id):
            raise MemberNotFoundException(f"Member ID {plan_data.member_id} not found.")

        # 2. Validate Trainer
        if not self.trainer_repo.get_by_id(plan_data.trainer_id):
            raise UserIsNotExistException(f"Trainer ID {plan_data.trainer_id} not found.")

        try:
            # 3. Archive old plans (Business Logic)
            # We ensure only one plan is ACTIVE at a time.
            self.plan_repo.archive_current_plans(plan_data.member_id)

            # 4. Create the new plan
            new_plan = self.plan_repo.create(plan_data)
            return new_plan

        except SQLAlchemyError as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Database error creating workout plan: {str(e)}")

    # =========================================================================
    # Logic 2: Get Active Plan
    # =========================================================================
    def get_member_active_plan(self, member_id: int) -> WorkoutPlanResponse:
        """
        Fetches the single currently active plan for a member.
        """
        if not self.member_repo.get_by_id(member_id):
            raise MemberNotFoundException("Member not found.")

        plan = self.plan_repo.get_active_plan(member_id)

        if not plan:
            # Depending on frontend requirements, return None or raise Error
            raise ResourceNotFoundException("No active workout plan found.")

        return plan

    # =========================================================================
    # Logic 3: Get History
    # =========================================================================
    def get_plan_history(self, member_id: int) -> List[WorkoutPlanResponse]:
        """
        Returns all past plans (Archived).
        """
        if not self.member_repo.get_by_id(member_id):
            raise MemberNotFoundException("Member not found.")

        return self.plan_repo.get_member_history(member_id)