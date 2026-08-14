from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.db.base_class import Base, SoftDeleteMixin


class Category(Base, SoftDeleteMixin):
    """
    Category = broad store/business category.

    Example:
    - Supermart
    - Medical
    - Wine Shop
    - Clothing
    """

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    # One category -> many category/product-type mapping rows
    product_type_links = relationship(
        "CategoryProductType",
        back_populates="category",
        cascade="all, delete-orphan",
    )

    # One category -> many product types through mapping rows
    product_types = relationship(
        "ProductType",
        secondary="category_product_types",
        back_populates="categories",
        viewonly=True,
    )
