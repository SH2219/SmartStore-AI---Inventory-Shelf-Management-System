from sqlalchemy.orm import Session  # Import Session class for database sessions.
from app.models.purchase import Purchase  # Import Purchase ORM model.
from app.schemas.purchase import PurchaseCreate  # Import PurchaseCreate schema for purchase input.


def create_purchase(db: Session, purchase: PurchaseCreate):  # Define the function that creates a new purchase record.
    db_obj = Purchase(**purchase.model_dump())  # Build a Purchase model instance from the validated schema data.
    db.add(db_obj)  # Add the new purchase to the current database session.
    db.commit()  # Commit the transaction so the purchase is saved.
    db.refresh(db_obj)  # Refresh the purchase instance with database-generated values.
    return db_obj  # Return the created purchase.


def get_purchases(db: Session):  # Define the function that retrieves all purchase records.
    return db.query(Purchase).all()  # Return every purchase from the database.


def get_purchase_by_id(db: Session, purchase_id: int):  # Define the function that retrieves one purchase by ID.
    return db.query(Purchase).filter(Purchase.id == purchase_id).first()  # Return the first matching purchase.
