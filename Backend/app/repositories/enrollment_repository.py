from sqlalchemy.orm import Session


from app.models.enrollment import Enrollment
from .base_repository import BaseRepository


class EnrollmentRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db, Enrollment)

    def get_by_member_and_class(self, member_id: int, class_id: int):
        """
        בדיקה האם מתאמן כבר רשום (או ברשימת המתנה) לשיעור הזה.
        מחזיר תוצאה רק אם הסטטוס הוא REGISTERED או WAITLIST.
        """
        return self.db.query(Enrollment).filter(
            Enrollment.member_id == member_id,
            Enrollment.class_session_id == class_id,
            Enrollment.status.in_(["REGISTERED", "WAITLIST"])
        ).first()

    def count_active_enrollments(self, class_id: int) -> int:
        """
        סופר כמה אנשים רשומים בפועל (תופסים מקום בקיבולת).
        לא כולל את רשימת ההמתנה.
        """
        return self.db.query(Enrollment).filter(
            Enrollment.class_session_id == class_id,
            Enrollment.status == "REGISTERED"
        ).count()

    def get_waiting_list(self, class_id: int):
        """
        שליפת רשימת ההמתנה לפי הסדר (מי שנרשם קודם - ראשון).
        זה קריטי למימוש 'ניהול תורים הוגן' מהדרישות.
        """
        return self.db.query(Enrollment).filter(
            Enrollment.class_session_id == class_id,
            Enrollment.status == "WAITLIST"
        ).order_by(Enrollment.created_at.asc()).all()