from sqlalchemy.orm import Session  # Import Session type for database interaction.
from app.models.bill_item import BillItem  # Import BillItem ORM model class.
from app.schemas.bill_item import BillItemCreate  # Import BillItemCreate schema class.


def create_bill_item(db: Session, item: BillItemCreate):  # Define the function that creates a bill item record.
    db_obj = BillItem(**item.model_dump())  # Build a BillItem model instance from the validated schema data.
    db.add(db_obj)  # Add the new bill item to the current database session.
    db.commit()  # Commit the transaction so the bill item is saved.
    db.refresh(db_obj)  # Refresh the bill item instance with database-generated values.
    return db_obj  # Return the created bill item.


def get_bill_item_by_id(db: Session, bill_item_id: int):  # Define the function that retrieves one bill item by ID.
    return db.query(BillItem).filter(BillItem.id == bill_item_id).first()  # Return the first matching bill item.


def get_bill_items(db: Session, bill_id: int):  # Define the function that retrieves bill items by bill ID.
    return db.query(BillItem).filter(BillItem.bill_id == bill_id).all()  # Return all bill items that belong to the given bill.
