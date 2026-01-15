from sqlalchemy import Column, Integer, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from app.database.db import Base
from datetime import datetime

class EntryLog(Base):
    __tablename__ = "entry_logs"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    entry_time = Column(DateTime, default=datetime.now)
    status = Column(String, nullable=False) # "APPROVED", "DENIED"
    rejection_reason = Column(String, nullable=True) # אם נדחה, למה? (למשל: "MEMBER_BANNED")

    # קשר למתאמן (אופציונלי, עוזר בשליפות)
    member = relationship("Member", backref="entry_logs")