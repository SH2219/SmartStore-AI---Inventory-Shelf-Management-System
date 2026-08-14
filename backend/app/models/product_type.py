from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.db.base_class import Base, SoftDeleteMixin


class ProductType(Base, SoftDeleteMixin):
    """
    ProductType = generic type of product.

    Example:
    - Milk
    - Juice
    - Ice Cream
    - Shirt
    """

    __tablename__ = "product_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    # One product type -> many category/product-type mapping rows
    category_links = relationship(
        "CategoryProductType",
        back_populates="product_type",
        cascade="all, delete-orphan",
    )

    # One product type -> many categories through mapping rows
    categories = relationship(
        "Category",
        secondary="category_product_types",
        back_populates="product_types",
        viewonly=True,
    )

    # One product type -> many actual products
    products = relationship(
        "Product",
        back_populates="product_type",
        cascade="all, delete",
    )
