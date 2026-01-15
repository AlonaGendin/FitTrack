from sqlalchemy.orm import Session
from app.models.user import User  # שים לב לייבוא המודל הנכון
from .base_repository import BaseRepository

class UserRepository(BaseRepository):
    def __init__(self, db: Session):
        # אתחול ה-BaseRepository עם המודל של User
        super().__init__(db, User)

    def get_by_email(self, email: str):
        """
        פונקציה קריטית ל-Login ולבדיקות כפילות.
        מחזירה משתמש לפי אימייל, או None אם לא קיים.
        """
        return self.db.query(self.model).filter(self.model.email == email).first()