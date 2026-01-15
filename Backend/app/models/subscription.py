from sqlalchemy import Column, Integer, ForeignKey, Date, String, Float
from sqlalchemy.orm import relationship
from app.database.db import Base


class Subscription(Base):

    __tablename__ = "subscriptions"

    # --- Identity ---
    id = Column(Integer, primary_key=True, index=True)
    # Foreign Keys: linking the subscription to a specific member and a specific plan.
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)  # The expiration date
    # Status can be: "ACTIVE", "EXPIRED", "CANCELLED", "FROZEN"
    status = Column(String, default="ACTIVE")
    price_paid = Column(Float, nullable=False)
    type = Column(String, nullable=True)
    entries_remaining = Column(Integer, nullable=True)

    # --- Relationships ---
    # Connection to the Member model (bidirectional)
    member = relationship("Member", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")

    @property
    def price(self):
        return self.price_paid