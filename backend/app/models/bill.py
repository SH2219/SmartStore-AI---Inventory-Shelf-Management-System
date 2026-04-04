from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base

class Bill(Base):
    """
    Bill = sales transaction

    Created when customer purchases items.
    """

    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)

    # Many bills → one store
    store_id = Column(
        Integer,
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at = Column(DateTime, default=datetime.utcnow)

    store = relationship("Store", back_populates="bills")

    # One bill → many items
    items = relationship(
        "BillItem",
        back_populates="bill",
        cascade="all, delete-orphan"
    )