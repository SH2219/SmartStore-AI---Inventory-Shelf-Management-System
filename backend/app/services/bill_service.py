from sqlalchemy.orm import Session  # Import Session for database transaction typing.
from app.crud.bill import create_bill  # Import bill creation CRUD function.
from app.crud.bill import get_bill_by_id  # Import single-bill fetch CRUD function.
from app.crud.bill import get_bills  # Import bill list CRUD function.
from app.crud.bill import get_bills_by_store  # Import store-scoped bill list CRUD function.
from app.schemas.bill import BillCreate  # Import BillCreate schema for input typing.


def get_bills_service(db: Session):  # Define the service that returns all bills.
    return get_bills(db)  # Delegate the bill list lookup to the CRUD layer.


def get_bill_by_id_service(db: Session, bill_id: int):  # Define the service that fetches one bill by ID.
    return get_bill_by_id(db, bill_id)  # Delegate the single-record lookup to the CRUD layer.


def get_bills_by_store_service(db: Session, store_id: int):  # Define the service that returns bills for one store.
    return get_bills_by_store(db, store_id)  # Delegate the store-scoped bill lookup to the CRUD layer.


def create_bill_service(db: Session, bill: BillCreate):  # Define the service that creates a new bill.
    return create_bill(db, bill)  # Delegate the create operation to the CRUD layer.
