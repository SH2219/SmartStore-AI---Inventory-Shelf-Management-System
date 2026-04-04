from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base

class Inventory(Base):
    """
    CORE TABLE (Most Important)

    Tracks:
    - Which product is in which store
    - Which compartment
    - Quantity

    Acts as:
    - Bridge table
    - Stock tracker
    - Source of truth
    """

    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)

    # Many inventory rows → one store
    store_id = Column(
        Integer,
        ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False
    )

    # Many inventory rows → one product
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False
    )

    # Many inventory rows → one compartment
    compartment_id = Column(
        Integer,
        ForeignKey("compartments.id", ondelete="CASCADE"),
        nullable=True
    )

    quantity = Column(Integer, default=0)
    status = Column(String, default="unallocated", nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow)

    # Prevent duplicate entries
    __table_args__ = (
        UniqueConstraint("store_id", "product_id", "compartment_id", "status"),
    )

    store = relationship("Store", back_populates="inventory_items")
    product = relationship("Product", back_populates="inventory_items")
    compartment = relationship("Compartment", back_populates="inventory_items")
