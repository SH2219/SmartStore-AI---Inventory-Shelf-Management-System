from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.crud.bill import (
    create_bill,  # Import bill creation CRUD function.
    get_bill_by_id,  # Import single-bill fetch CRUD function.
    get_bills,  # Import bill list CRUD function.
    get_bills_by_store,  # Import store-scoped bill list CRUD function.
)
from app.schemas.bill import BillCreate  # Import BillCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback


def get_bills_service(db: Session):  # Define the service that returns all bills.
    return get_bills(db)  # Delegate the bill list lookup to the CRUD layer.


def get_bill_by_id_service(
    db: Session, bill_id: int
):  # Define the service that fetches one bill by ID.
    return get_bill_by_id(
        db, bill_id
    )  # Delegate the single-record lookup to the CRUD layer.


def get_bills_by_store_service(
    db: Session, store_id: int
):  # Define the service that returns bills for one store.
    return get_bills_by_store(
        db, store_id
    )  # Delegate the store-scoped bill lookup to the CRUD layer.


def create_bill_service(
    db: Session, bill: BillCreate
):  # Define the service that creates a new bill.
    created_bill = create_bill(
        db, bill
    )  # Build the bill inside the current transaction.
    commit_or_rollback(db, [created_bill])  # Commit once so failures roll back cleanly.
    return created_bill  # Return the committed bill.
