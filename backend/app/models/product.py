from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.db.base_class import Base, SoftDeleteMixin


class Product(Base, SoftDeleteMixin):
    """
    Product = actual sellable product.

    This is the real item that comes from vendors
    and is stored in inventory and sold in billing.

    Example:
    - Amul Toned Milk 500ml
    - Cadbury Dairy Milk 50g
    - Tropicana Orange Juice 1L
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    barcode = Column(String, unique=True, index=True)
    unit = Column(String)

    # Many products -> one product type
    product_type_id = Column(
        Integer,
        ForeignKey("product_types.id", ondelete="CASCADE"),
        nullable=False,
    )

    product_type = relationship("ProductType", back_populates="products")

    # One product -> many inventory records
    inventory_items = relationship(
        "Inventory",
        back_populates="product",
        cascade="all, delete-orphan",
    )

    # One product -> many bill items
    bill_items = relationship(
        "BillItem",
        back_populates="product",
    )

    # One product -> many purchase items
    purchase_items = relationship(
        "PurchaseItem",
        back_populates="product",
    )
