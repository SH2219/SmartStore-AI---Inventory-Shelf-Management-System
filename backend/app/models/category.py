from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.db.base_class import SoftDeleteMixin
class Category(Base, SoftDeleteMixin):
    """
    Category = classification of products

    Example:
    - Grocery
    - Medical
    - Electronics
    """

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    # One category → many products
    products = relationship(
        "Product",
        back_populates="category",
        cascade="all, delete"
    )