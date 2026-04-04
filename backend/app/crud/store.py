from sqlalchemy.orm import Session  # Import SQLAlchemy Session type for database operations.
from app.models.store import Store  # Import the Store ORM model.
from app.schemas.store import StoreCreate  # Import the StoreCreate schema for input validation.


def create_store(db: Session, store: StoreCreate):  # Define the function that creates a new store.
    db_store = Store(**store.model_dump())  # Build a Store model instance from the validated schema data.
    db.add(db_store)  # Add the new store to the current database session.
    db.commit()  # Commit the transaction so the store is saved.
    db.refresh(db_store)  # Refresh the store instance with database-generated values.
    return db_store  # Return the created store.


def get_stores(db: Session):  # Define the function that retrieves all active stores.
    return db.query(Store).filter(Store.is_deleted == False).all()  # Return all stores that are not soft deleted.


def get_store_by_id(db: Session, store_id: int):  # Define the function that retrieves one active store by ID.
    return db.query(Store).filter(Store.id == store_id, Store.is_deleted == False).first()  # Return the first matching active store.


def update_store(db: Session, store_id: int, updated_data: StoreCreate):  # Define the function that updates an existing store.
    db_store = get_store_by_id(db, store_id)  # Read the active store before trying to update it.

    if not db_store:  # Check whether the store exists.
        return None  # Return None when the store was not found.

    db_store.name = updated_data.name  # Update the store name.
    db_store.location = updated_data.location  # Update the optional store location.
    db.commit()  # Commit the store changes to the database.
    db.refresh(db_store)  # Refresh the store instance with the committed state.
    return db_store  # Return the updated store.


def delete_store(db: Session, store_id: int):  # Define the function that soft deletes a store by ID.
    db_store = get_store_by_id(db, store_id)  # Read the active store before trying to delete it.

    if not db_store:  # Check whether the store exists.
        return None  # Return None when the store was not found.

    db_store.is_deleted = True  # Mark the store as soft deleted.
    db.commit()  # Commit the soft-delete update to the database.
    db.refresh(db_store)  # Refresh the store instance with the committed state.
    return db_store  # Return the soft-deleted store.
