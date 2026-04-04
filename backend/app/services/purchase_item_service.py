from sqlalchemy.orm import Session  # Import Session for database transaction typing.
from app.crud.purchase_item import create_purchase_item  # Import purchase-item creation CRUD function.
from app.crud.purchase_item import get_purchase_item_by_id  # Import single purchase-item fetch CRUD function.
from app.crud.purchase_item import get_purchase_items  # Import purchase-item list CRUD function.
from app.schemas.purchase_item import PurchaseItemCreate  # Import PurchaseItemCreate schema for input typing.


def get_purchase_items_service(db: Session, purchase_id: int):  # Define the service that returns items for one purchase.
    return get_purchase_items(db, purchase_id)  # Delegate the purchase-item lookup to the CRUD layer.


def get_purchase_item_by_id_service(db: Session, purchase_item_id: int):  # Define the service that fetches one purchase item by ID.
    return get_purchase_item_by_id(db, purchase_item_id)  # Delegate the single-record lookup to the CRUD layer.


def create_purchase_item_service(db: Session, item: PurchaseItemCreate):  # Define the service that creates a new purchase item.
    return create_purchase_item(db, item)  # Delegate the create operation to the CRUD layer.
