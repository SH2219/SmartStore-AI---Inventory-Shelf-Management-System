from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.db.base_class import SoftDeleteMixin

class Store(Base, SoftDeleteMixin):
    """
    Store = ROOT ENTITY (Tenant)

    Represents a physical store.
    All operations (inventory, billing, compartments) are scoped by store.

    Why important:
    - Enables multi-store system
    - Data isolation per store
    """

    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    location = Column(String)

    # One store → many compartments (shelves)
    compartments = relationship(
        "Compartment",
        back_populates="store",
        cascade="all, delete-orphan"
    )

    # One store → many inventory records
    inventory_items = relationship(
        "Inventory",
        back_populates="store",
        cascade="all, delete-orphan"
    )

    # One store → many bills
    bills = relationship(
        "Bill",
        back_populates="store",
        cascade="all, delete-orphan"
    )

    # One store -> many purchases
    purchases = relationship(
        "Purchase",
        back_populates="store",
        cascade="all, delete-orphan"
    )
