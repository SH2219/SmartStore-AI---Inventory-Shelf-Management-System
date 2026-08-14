from sqlalchemy.orm import Session  # Import Session for database interactions.

from app.models.product_suggestion import (
    ProductSuggestion,  # Import the ProductSuggestion ORM model.
)
from app.schemas.product_suggestion import (
    ProductSuggestionCreate,  # Import the ProductSuggestionCreate schema.
)


def create_product_suggestion(
    db: Session, suggestion: ProductSuggestionCreate
):  # Define the function that creates a new product suggestion.
    db_obj = ProductSuggestion(
        **suggestion.model_dump()
    )  # Build a ProductSuggestion model instance from the validated schema data.
    db.add(db_obj)  # Add the new suggestion to the current database session.
    db.flush()  # Flush so the suggestion gets an ID inside the current transaction.
    return db_obj  # Return the created suggestion.


def get_product_suggestions(
    db: Session,
):  # Define the function that retrieves all product suggestions.
    return db.query(
        ProductSuggestion
    ).all()  # Return every product suggestion from the database.


def get_product_suggestion_by_id(
    db: Session, suggestion_id: int
):  # Define the function that retrieves one product suggestion by ID.
    return (
        db.query(ProductSuggestion)
        .filter(ProductSuggestion.id == suggestion_id)
        .first()
    )  # Return the first matching suggestion.
