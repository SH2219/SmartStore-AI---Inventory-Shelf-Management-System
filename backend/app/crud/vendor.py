from sqlalchemy.orm import Session  # Import Session type for database operations.

from app.models.vendor import Vendor  # Import the Vendor ORM model.
from app.schemas.vendor import (
    VendorCreate,
)  # Import the VendorCreate schema for input typing.


def create_vendor(
    db: Session, vendor: VendorCreate
):  # Define the function that creates a new vendor.
    db_vendor = Vendor(
        **vendor.model_dump()
    )  # Build a Vendor model instance from the validated schema data.
    db.add(db_vendor)  # Add the new vendor to the current database session.
    db.flush()  # Flush so the new vendor gets an ID inside the current transaction.
    return db_vendor  # Return the created vendor.


def get_vendors(db: Session):  # Define the function that retrieves all active vendors.
    return (
        db.query(Vendor).filter(Vendor.is_deleted.is_(False)).all()
    )  # Return all vendors that are not soft deleted.


def get_vendor_by_id(
    db: Session, vendor_id: int
):  # Define the function that retrieves one active vendor by ID.
    return (
        db.query(Vendor)
        .filter(Vendor.id == vendor_id, Vendor.is_deleted.is_(False))
        .first()
    )  # Return the first matching active vendor.


def update_vendor(
    db: Session, vendor_id: int, updated_data: VendorCreate
):  # Define the function that updates an existing vendor.
    db_vendor = get_vendor_by_id(
        db, vendor_id
    )  # Read the active vendor before trying to update it.

    if not db_vendor:  # Check whether the vendor exists.
        return None  # Return None when the vendor was not found.

    db_vendor.name = updated_data.name  # Update the vendor name.
    db_vendor.contact = updated_data.contact  # Update the optional vendor contact.
    return db_vendor  # Return the updated vendor.


def delete_vendor(
    db: Session, vendor_id: int
):  # Define the function that soft deletes a vendor by ID.
    db_vendor = get_vendor_by_id(
        db, vendor_id
    )  # Read the active vendor before trying to delete it.

    if not db_vendor:  # Check whether the vendor exists.
        return None  # Return None when the vendor was not found.

    db_vendor.is_deleted = True  # Mark the vendor as soft deleted.
    return db_vendor  # Return the soft-deleted vendor.
