from sqlalchemy.orm import Session  # Import Session for database transaction typing.
from app.crud.bill_item import create_bill_item  # Import bill-item creation CRUD function.
from app.crud.bill_item import get_bill_item_by_id  # Import single bill-item fetch CRUD function.
from app.crud.bill_item import get_bill_items  # Import bill-item list CRUD function.
from app.schemas.bill_item import BillItemCreate  # Import BillItemCreate schema for input typing.


def get_bill_items_service(db: Session, bill_id: int):  # Define the service that returns items for one bill.
    return get_bill_items(db, bill_id)  # Delegate the bill-item lookup to the CRUD layer.


def get_bill_item_by_id_service(db: Session, bill_item_id: int):  # Define the service that fetches one bill item by ID.
    return get_bill_item_by_id(db, bill_item_id)  # Delegate the single-record lookup to the CRUD layer.


def create_bill_item_service(db: Session, item: BillItemCreate):  # Define the service that creates a new bill item.
    return create_bill_item(db, item)  # Delegate the create operation to the CRUD layer.
