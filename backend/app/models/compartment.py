from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Compartment(Base):
    """
    Compartment = shelf or storage unit

    Each store has multiple compartments.
    Used for AI-based product placement.
    """

    __tablename__ = "compartments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    capacity = Column(Integer)

    # Many compartments → one store
    store_id = Column(
        Integer,
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False
    )

    store = relationship("Store", back_populates="compartments")

    # One compartment → many inventory items
    inventory_items = relationship(
        "Inventory",
        back_populates="compartment",
        cascade="all, delete-orphan"
    )