import enum
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum as SQLAlchemyEnum, String
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.db import Base
from datetime import datetime


class EnrollmentStatus(enum.Enum):
    CONFIRMED = "CONFIRMED"  # רשום
    WAITLIST = "WAITLIST"  # בהמתנה
    CANCELLED = "CANCELLED"  # בוטל


class CancellationSource(enum.Enum):
    MEMBER = "MEMBER"
    ADMIN = "ADMIN"
    SYSTEM = "SYSTEM"
    TRAINER = "TRAINER"


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    class_session_id = Column(Integer, ForeignKey("class_sessions.id"), nullable=False)

    # סטטוס: ENROLLED (רשום), WAITING_LIST (המתנה), CANCELLED (בוטל)
    status = Column(String, default="ENROLLED")
    created_at = Column(DateTime, default=datetime.utcnow)

    # קשרים
    member = relationship("Member", back_populates="enrollments")
    class_session = relationship("ClassSession", back_populates="enrollments")