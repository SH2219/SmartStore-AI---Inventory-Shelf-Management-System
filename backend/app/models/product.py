from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.db.base_class import SoftDeleteMixin

class Product(Base, SoftDeleteMixin):
    """
    Product = global item

    Shared across all stores.

    Example:
    - Milk
    - Laptop
    - Medicine
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    barcode = Column(String, unique=True, index=True)
    unit = Column(String)

    # Many products → one category
    category_id = Column(
        Integer,
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False
    )

    category = relationship("Category", back_populates="products")

    # One product → many inventory records
    inventory_items = relationship(
        "Inventory",
        back_populates="product",
        cascade="all, delete-orphan"
    )

    # One product -> many bill items
    bill_items = relationship(
        "BillItem",
        back_populates="product"
    )

    # One product -> many purchase items
    purchase_items = relationship(
        "PurchaseItem",
        back_populates="product"
    )
