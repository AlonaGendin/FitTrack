from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

# Import Models and Repositories
from app.models.member import Member
from app.models.entry_log import EntryLog
from app.repositories.member_repository import MemberRepository

# Import Schemas
from app.schemas.member_schema import MemberCreate, MemberUpdate, MemberResponse

# Import Validators
from app.utils.validators import (
    validate_email_format,
    validate_password_strength,
    validate_israeli_phone
)

# Import Exceptions (Based on your provided list)
from app.exceptions.exceptions import (
    UserAlreadyExistsException,
    IncorrectEmailException,
    IncorrectPasswordException,
    IncorrectPhoneNumberException,
    UserIsNotExistException,
    MemberNotFoundException,
    UserAccessDeniedException,
    DatabaseErrorException
)


class MemberService:
    def __init__(self, db: Session):
        self.db = db
        self.member_repo = MemberRepository(db)

    # =========================================================================
    # Logic 1: Smart Registration (No Encryption)
    # =========================================================================
    def register_new_member(self, member_data: MemberCreate) -> MemberResponse:
        # 1. Validation Checks
        if not validate_email_format(member_data.email):
            raise IncorrectEmailException("The format of the email is incorrect.")

        if not validate_password_strength(member_data.password):
            raise IncorrectPasswordException("The password is too weak.")

        if member_data.phone and not validate_israeli_phone(member_data.phone):
            raise IncorrectPhoneNumberException("Phone must start with '05' and contain 10 digits.")

        # 2. Business Logic: Check if user already exists
        if self.member_repo.get_by_email(member_data.email):
            raise UserAlreadyExistsException(f"The email {member_data.email} already exists.")

        if self.member_repo.get_by_phone(member_data.phone):
            raise UserAlreadyExistsException(f"The phone number {member_data.phone} already exists.")

        # 3. Save to Database (Plain Text Password)
        try:
            # Convert to dictionary/model and send to Repo
            new_member = self.member_repo.create(member_data)
            return new_member

        except SQLAlchemyError as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Database error: {str(e)}")
        except Exception as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Unexpected error: {str(e)}")

    # =========================================================================
    # Logic 2: Check Entry Eligibility (Logic Only)
    # =========================================================================
    def check_entry_eligibility(self, member_id: int) -> bool:
        member = self.member_repo.get_by_id(member_id)
        if not member:
            raise UserIsNotExistException("The member does not exist in the system.")

        # Check status (Case Insensitive)
        status = str(getattr(member, 'status', 'ACTIVE')).upper()

        if status == "BANNED":
            raise UserAccessDeniedException("The user is banned.")

        if status == "FROZEN":
            raise UserAccessDeniedException("Access denied - the member is frozen.")

        return True

    # =========================================================================
    # Logic 3: Process Check-In (Logic + Logging)
    # =========================================================================
    def process_check_in(self, member_id: int):
        """
        Performs entry check, logs the result in EntryLog, and returns the response.
        """
        member = self.member_repo.get_by_id(member_id)

        # Default: Denied
        status = "DENIED"
        reason = "MEMBER_NOT_FOUND"

        if member:
            member_status = str(getattr(member, 'status', 'ACTIVE')).upper()

            if member_status == "BANNED":
                reason = "MEMBER_BANNED"
            elif member_status == "FROZEN":
                reason = "MEMBER_FROZEN"
            elif member_status == "CANCELLED":
                reason = "MEMBER_CANCELLED"
            else:
                # If everything is OK
                status = "APPROVED"
                reason = None

        # --- Save Log to DB ---
        if member:
            new_log = EntryLog(
                member_id=member.id,
                entry_time=datetime.now(),
                status=status,
                rejection_reason=reason
            )
            self.db.add(new_log)
            self.db.commit()

        return {
            "status": status,
            "reason": reason,
            "member_name": f"{member.first_name} {member.last_name}" if member else "Unknown",
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    # =========================================================================
    # Logic 4: Get and Update Profile
    # =========================================================================
    def get_member_profile(self, member_id: int) -> MemberResponse:
        member = self.member_repo.get_by_id(member_id)
        if not member:
            raise MemberNotFoundException("Member not found.")
        return member

    def update_member_details(self, member_id: int, member_update: MemberUpdate) -> MemberResponse:
        # 1. Fetch the member
        member = self.get_member_profile(member_id)  # Raises error if not found

        # 2. Update via Repository
        try:
            updated_member = self.member_repo.update(member, member_update)
            return updated_member
        except SQLAlchemyError as e:
            self.db.rollback()
            raise DatabaseErrorException(f"Failed to update member: {str(e)}")