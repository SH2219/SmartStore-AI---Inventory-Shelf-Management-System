from sqlalchemy.orm import Session  # Import Session class for database operations.

from app.models.purchase_item import PurchaseItem  # Import PurchaseItem ORM model.
from app.schemas.purchase_item import (
    PurchaseItemCreate,  # Import schema used to create purchase items.
)


def create_purchase_item(
    db: Session, item: PurchaseItemCreate
):  # Define the function that creates a purchase item.
    db_obj = PurchaseItem(
        **item.model_dump()
    )  # Build a PurchaseItem model instance from the validated schema data.
    db.add(db_obj)  # Add the new purchase item to the current database session.
    db.flush()  # Flush so the purchase item gets an ID inside the current transaction.
    return db_obj  # Return the created purchase item.


def get_purchase_item_by_id(
    db: Session, purchase_item_id: int
):  # Define the function that retrieves one purchase item by ID.
    return (
        db.query(PurchaseItem).filter(PurchaseItem.id == purchase_item_id).first()
    )  # Return the first matching purchase item.


def get_purchase_items(
    db: Session, purchase_id: int
):  # Define the function that gets purchase items by purchase ID.
    return (
        db.query(PurchaseItem).filter(PurchaseItem.purchase_id == purchase_id).all()
    )  # Return all purchase items that belong to the given purchase.
