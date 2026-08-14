from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.crud.category_suggestion import (
    create_category_suggestion,  # Import category-suggestion creation CRUD function.
    get_category_suggestion_by_id,  # Import single category-suggestion fetch CRUD function.
    get_category_suggestions,  # Import category-suggestion list CRUD function.
)
from app.schemas.category_suggestion import (
    CategorySuggestionCreate,  # Import CategorySuggestionCreate schema for input typing.
)
from app.services.transaction_service import commit_or_rollback


def get_category_suggestions_service(
    db: Session,
):  # Define the service that returns all category suggestions.
    return get_category_suggestions(
        db
    )  # Delegate the suggestion list lookup to the CRUD layer.


def get_category_suggestion_by_id_service(
    db: Session, suggestion_id: int
):  # Define the service that fetches one category suggestion by ID.
    return get_category_suggestion_by_id(
        db, suggestion_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_category_suggestion_service(
    db: Session, suggestion: CategorySuggestionCreate
):  # Define the service that creates a new category suggestion.
    created_suggestion = create_category_suggestion(
        db, suggestion
    )  # Build the suggestion inside the current transaction.
    commit_or_rollback(
        db, [created_suggestion]
    )  # Commit once so failures roll back cleanly.
    return created_suggestion  # Return the committed suggestion.
