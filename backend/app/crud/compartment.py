from sqlalchemy.orm import Session  # Import the SQLAlchemy Session type for database operations.
from app.models.compartment import Compartment  # Import the Compartment ORM model.
from app.schemas.compartment import CompartmentCreate  # Import the CompartmentCreate schema for input typing.


def create_compartment(db: Session, compartment: CompartmentCreate):  # Define the function that creates a new compartment record.
    db_obj = Compartment(**compartment.model_dump())  # Build a Compartment model instance from the validated schema data.
    db.add(db_obj)  # Add the new compartment to the current database session.
    db.commit()  # Commit the transaction so the compartment is saved.
    db.refresh(db_obj)  # Refresh the compartment instance with database-generated values.
    return db_obj  # Return the created compartment.


def get_compartments(db: Session):  # Define the function that retrieves all compartment records.
    return db.query(Compartment).all()  # Return every compartment from the database.


def get_compartment_by_id(db: Session, compartment_id: int):  # Define the function that retrieves one compartment by ID.
    return db.query(Compartment).filter(Compartment.id == compartment_id).first()  # Return the first matching compartment.


def update_compartment(db: Session, compartment_id: int, updated_data: CompartmentCreate):  # Define the function that updates an existing compartment.
    db_obj = get_compartment_by_id(db, compartment_id)  # Read the compartment before trying to update it.

    if not db_obj:  # Check whether the compartment exists.
        return None  # Return None when the compartment was not found.

    db_obj.name = updated_data.name  # Update the compartment name.
    db_obj.capacity = updated_data.capacity  # Update the optional capacity.
    db_obj.store_id = updated_data.store_id  # Update the related store ID.
    db.commit()  # Commit the compartment changes to the database.
    db.refresh(db_obj)  # Refresh the compartment instance with the committed state.
    return db_obj  # Return the updated compartment.


def delete_compartment(db: Session, compartment_id: int):  # Define the function that deletes a compartment by ID.
    db_obj = get_compartment_by_id(db, compartment_id)  # Read the compartment before trying to delete it.

    if not db_obj:  # Check whether the compartment exists.
        return None  # Return None when the compartment was not found.

    db.delete(db_obj)  # Mark the compartment for hard deletion.
    db.commit()  # Commit the delete transaction to the database.
    return db_obj  # Return the deleted compartment.
