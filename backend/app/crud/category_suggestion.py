from sqlalchemy.orm import Session  # Import Session for database interactions.

from app.models.category_suggestion import (
    CategorySuggestion,  # Import the CategorySuggestion ORM model.
)
from app.schemas.category_suggestion import (
    CategorySuggestionCreate,  # Import the CategorySuggestionCreate schema.
)


def create_category_suggestion(
    db: Session, suggestion: CategorySuggestionCreate
):  # Define the function that creates a new category suggestion.
    db_obj = CategorySuggestion(
        **suggestion.model_dump()
    )  # Build a CategorySuggestion model instance from the validated schema data.
    db.add(db_obj)  # Add the new suggestion to the current database session.
    db.flush()  # Flush so the suggestion gets an ID inside the current transaction.
    return db_obj  # Return the created suggestion.


def get_category_suggestions(
    db: Session,
):  # Define the function that retrieves all category suggestions.
    return db.query(
        CategorySuggestion
    ).all()  # Return every category suggestion from the database.


def get_category_suggestion_by_id(
    db: Session, suggestion_id: int
):  # Define the function that retrieves one category suggestion by ID.
    return (
        db.query(CategorySuggestion)
        .filter(CategorySuggestion.id == suggestion_id)
        .first()
    )  # Return the first matching suggestion.
