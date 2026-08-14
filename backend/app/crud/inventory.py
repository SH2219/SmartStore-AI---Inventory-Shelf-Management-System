from sqlalchemy.orm import Session  # Import Session type for database transactions.

from app.models.inventory import Inventory  # Import Inventory model for ORM queries.
from app.schemas.inventory import (
    InventoryCreate,  # Import InventoryCreate schema for request validation.
)


def create_inventory(
    db: Session, inventory: InventoryCreate
):  # Define the function that creates or increments inventory.
    existing = (
        db.query(Inventory)
        .filter(
            Inventory.store_id == inventory.store_id,
            Inventory.product_id == inventory.product_id,
            Inventory.compartment_id == inventory.compartment_id,
            Inventory.status == inventory.status,
        )
        .first()
    )  # Look for an existing inventory row for the same store, product, compartment, and status.

    if existing:  # Check whether a matching inventory row already exists.
        existing.quantity += (
            inventory.quantity
        )  # Increase the quantity instead of creating a duplicate row.
        db.flush()  # Flush so later work in the same transaction sees the updated quantity.
        return existing  # Return the updated inventory row.

    db_obj = Inventory(
        **inventory.model_dump()
    )  # Build a new Inventory model instance from the validated schema data.
    db.add(db_obj)  # Add the new inventory row to the current database session.
    db.flush()  # Flush so the new inventory row gets an ID inside the current transaction.
    return db_obj  # Return the created inventory row.


def get_inventory(
    db: Session,
):  # Define the function that retrieves all inventory rows.
    return db.query(Inventory).all()  # Return every inventory row from the database.


def get_inventory_by_id(
    db: Session, inventory_id: int
):  # Define the function that retrieves one inventory row by ID.
    return (
        db.query(Inventory).filter(Inventory.id == inventory_id).first()
    )  # Return the first matching inventory row.


def get_inventory_by_store(
    db: Session, store_id: int
):  # Define the function that retrieves inventory for one store.
    return (
        db.query(Inventory).filter(Inventory.store_id == store_id).all()
    )  # Return every inventory row that belongs to the given store.


def get_inventory_by_status(
    db: Session, store_id: int, status: str
):  # Define the function that retrieves inventory for one store filtered by allocation status.
    return (
        db.query(Inventory)
        .filter(Inventory.store_id == store_id, Inventory.status == status)
        .all()
    )  # Return every inventory row in the given store that matches the requested status.


def update_inventory(
    db: Session, inventory_id: int, updated_data: InventoryCreate
):  # Define the function that updates an existing inventory row.
    db_obj = get_inventory_by_id(
        db, inventory_id
    )  # Read the inventory row before trying to update it.

    if not db_obj:  # Check whether the inventory row exists.
        return None  # Return None when the inventory row was not found.

    existing_target = (
        db.query(Inventory)
        .filter(
            Inventory.store_id == updated_data.store_id,
            Inventory.product_id == updated_data.product_id,
            Inventory.compartment_id == updated_data.compartment_id,
            Inventory.status == updated_data.status,
            Inventory.id != inventory_id,
        )
        .first()
    )  # Look for another inventory row that already owns the target store-product-compartment-status combination.

    if (
        existing_target
    ):  # Check whether moving this inventory row would create a duplicate unique combination.
        existing_target.quantity += (
            updated_data.quantity
        )  # Merge the provided quantity into the already existing target row.
        db.delete(db_obj)  # Remove the old row so the unique constraint stays valid.
        db.flush()  # Flush so the merged row and delete are visible inside the current transaction.
        return existing_target  # Return the merged inventory row.

    db_obj.store_id = updated_data.store_id  # Update the related store ID.
    db_obj.product_id = updated_data.product_id  # Update the related product ID.
    db_obj.compartment_id = (
        updated_data.compartment_id
    )  # Update the related compartment ID.
    db_obj.quantity = (
        updated_data.quantity
    )  # Replace the inventory quantity with the provided value.
    db_obj.status = (
        updated_data.status
    )  # Update the allocation status of the inventory row.
    db.flush()  # Flush so later work in the same transaction sees the updated row.
    return db_obj  # Return the updated inventory row.


def delete_inventory(
    db: Session, inventory_id: int
):  # Define the function that deletes an inventory row by ID.
    db_obj = get_inventory_by_id(
        db, inventory_id
    )  # Read the inventory row before trying to delete it.

    if not db_obj:  # Check whether the inventory row exists.
        return None  # Return None when the inventory row was not found.

    db.delete(db_obj)  # Mark the inventory row for hard deletion.
    return db_obj  # Return the deleted inventory row.
