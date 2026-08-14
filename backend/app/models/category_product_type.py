from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class CategoryProductType(Base):
    """
    CategoryProductType = mapping between categories and product types.

    This keeps Category and ProductType minimal while still defining
    which product types belong under which category in the UI flow.
    """

    __tablename__ = "category_product_types"

    id = Column(Integer, primary_key=True, index=True)

    category_id = Column(
        Integer,
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
    )

    product_type_id = Column(
        Integer,
        ForeignKey("product_types.id", ondelete="CASCADE"),
        nullable=False,
    )

    __table_args__ = (UniqueConstraint("category_id", "product_type_id"),)

    category = relationship("Category", back_populates="product_type_links")
    product_type = relationship("ProductType", back_populates="category_links")
