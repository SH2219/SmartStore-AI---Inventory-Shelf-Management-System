from sqlalchemy import Column, Integer, String

from app.db.base_class import Base


class CategorySuggestion(Base):
    """
    Stores user-suggested categories.

    Example:
    User types: "Organic Food"
    → Not found → saved here
    """

    __tablename__ = "category_suggestions"

    id = Column(Integer, primary_key=True, index=True)

    # Suggested category name
    name = Column(String, nullable=False)

    # Optional: who suggested (future: user_id)
    suggested_by = Column(String, nullable=True)
