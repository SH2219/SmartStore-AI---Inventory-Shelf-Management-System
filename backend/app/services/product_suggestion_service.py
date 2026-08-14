from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.crud.product_suggestion import (
    create_product_suggestion,  # Import product-suggestion creation CRUD function.
    get_product_suggestion_by_id,  # Import single product-suggestion fetch CRUD function.
    get_product_suggestions,  # Import product-suggestion list CRUD function.
)
from app.schemas.product_suggestion import (
    ProductSuggestionCreate,  # Import ProductSuggestionCreate schema for input typing.
)
from app.services.transaction_service import commit_or_rollback


def get_product_suggestions_service(
    db: Session,
):  # Define the service that returns all product suggestions.
    return get_product_suggestions(
        db
    )  # Delegate the suggestion list lookup to the CRUD layer.


def get_product_suggestion_by_id_service(
    db: Session, suggestion_id: int
):  # Define the service that fetches one product suggestion by ID.
    return get_product_suggestion_by_id(
        db, suggestion_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_product_suggestion_service(
    db: Session, suggestion: ProductSuggestionCreate
):  # Define the service that creates a new product suggestion.
    created_suggestion = create_product_suggestion(
        db, suggestion
    )  # Build the suggestion inside the current transaction.
    commit_or_rollback(
        db, [created_suggestion]
    )  # Commit once so failures roll back cleanly.
    return created_suggestion  # Return the committed suggestion.
