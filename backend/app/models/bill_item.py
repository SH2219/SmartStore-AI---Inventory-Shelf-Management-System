from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class BillItem(Base):
    """
    BillItem = individual item inside a bill

    Example:
    Bill → Milk x2, Bread x1
    """

    __tablename__ = "bill_items"

    id = Column(Integer, primary_key=True, index=True)

    bill_id = Column(
        Integer,
        ForeignKey("bills.id", ondelete="CASCADE")
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id")
    )

    quantity = Column(Integer)
    price = Column(Integer)

    bill = relationship("Bill", back_populates="items")
    product = relationship("Product", back_populates="bill_items")