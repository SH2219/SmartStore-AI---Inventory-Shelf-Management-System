from sqlalchemy import Column, Integer, String

from app.db.base_class import Base


class ProductSuggestion(Base):
    """
    Stores user-suggested products.

    Example:
    "Protein Bar XYZ"
    """

    __tablename__ = "product_suggestions"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    barcode = Column(String, nullable=True)

    suggested_by = Column(String, nullable=True)
