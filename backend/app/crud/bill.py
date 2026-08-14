from sqlalchemy.orm import Session  # Import Session type for database session typing.

from app.models.bill import Bill  # Import Bill ORM model.
from app.schemas.bill import (
    BillCreate,
)  # Import BillCreate schema for bill creation data.


def create_bill(
    db: Session, bill: BillCreate
):  # Define the function that creates a new bill record.
    db_obj = Bill(
        **bill.model_dump()
    )  # Build a Bill model instance from the validated schema data.
    db.add(db_obj)  # Add the new bill to the current database session.
    db.flush()  # Flush so the bill gets an ID inside the current transaction.
    return db_obj  # Return the created bill.


def get_bills(db: Session):  # Define the function that retrieves all bills.
    return db.query(Bill).all()  # Return every bill from the database.


def get_bill_by_id(
    db: Session, bill_id: int
):  # Define the function that retrieves one bill by ID.
    return (
        db.query(Bill).filter(Bill.id == bill_id).first()
    )  # Return the first matching bill.


def get_bills_by_store(
    db: Session, store_id: int
):  # Define the function that retrieves bills filtered by store ID.
    return (
        db.query(Bill).filter(Bill.store_id == store_id).all()
    )  # Return all bills for the given store.
