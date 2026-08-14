from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.crud.purchase import (
    create_purchase,  # Import purchase creation CRUD function.
    get_purchase_by_id,  # Import single-purchase fetch CRUD function.
    get_purchases,  # Import purchase list CRUD function.
)
from app.schemas.purchase import (
    PurchaseCreate,
)  # Import PurchaseCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback


def get_purchases_service(
    db: Session,
):  # Define the service that returns all purchases.
    return get_purchases(db)  # Delegate the purchase list lookup to the CRUD layer.


def get_purchase_by_id_service(
    db: Session, purchase_id: int
):  # Define the service that fetches one purchase by ID.
    return get_purchase_by_id(
        db, purchase_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_purchase_service(
    db: Session, purchase: PurchaseCreate
):  # Define the service that creates a new purchase.
    created_purchase = create_purchase(
        db, purchase
    )  # Build the purchase inside the current transaction.
    commit_or_rollback(
        db, [created_purchase]
    )  # Commit once so failures roll back cleanly.
    return created_purchase  # Return the committed purchase.
