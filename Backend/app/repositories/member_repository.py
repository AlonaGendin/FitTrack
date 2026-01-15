from sqlalchemy.orm import Session
from typing import Optional
from app.models.member import Member
from .base_repository import BaseRepository

class MemberRepository(BaseRepository):
    def __init__(self, db: Session):
        # Pass the DB session and the specific Member model to the parent
        super().__init__(db, Member)

    # --- Custom Methods specific to Members ---

    def get_by_email(self, email: str) -> Optional[Member]:
        """
        Find a member by their email address.
        """
        return self.db.query(Member).filter(Member.email == email).first()

    def get_by_phone(self, phone: str) -> Optional[Member]:
        """
        Find a member by phone number.
        Crucial for quick check-ins or lookups at the front desk.
        """
        return self.db.query(Member).filter(Member.phone == phone).first()