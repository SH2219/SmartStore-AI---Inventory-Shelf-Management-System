import json  # Import json so cached vendor data can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import redis_client  # Import the shared Redis client for caching.
from app.crud.vendor import (
    create_vendor,  # Import vendor creation CRUD function.
    delete_vendor,  # Import vendor soft-delete CRUD function.
    get_vendor_by_id,  # Import single-vendor fetch CRUD function.
    get_vendors,  # Import vendor list CRUD function.
    update_vendor,  # Import vendor update CRUD function.
)
from app.models.vendor import (
    Vendor,
)  # Import Vendor model so restore can query deleted rows too.
from app.schemas.vendor import (
    VendorCreate,
)  # Import VendorCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback

CACHE_KEY = "vendors"  # Define the Redis cache key used for the vendor list.


def get_vendors_service(
    db: Session,
):  # Define the service that returns all active vendors.
    cached_vendors = redis_client.get(
        CACHE_KEY
    )  # Try to read the vendor list from Redis first.

    if cached_vendors:  # Check whether cached data was found.
        return json.loads(
            cached_vendors
        )  # Return the cached JSON payload as Python data.

    vendors = get_vendors(db)  # Read the active vendor list from the database.

    vendor_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized vendor dictionary.
            "id": vendor.id,  # Include the vendor ID.
            "name": vendor.name,  # Include the vendor name.
            "contact": vendor.contact,  # Include the optional vendor contact.
        }  # Finish the serialized vendor dictionary.
        for vendor in vendors  # Repeat for every vendor returned from the database.
    ]  # Finish the serialized vendor list.

    redis_client.set(
        CACHE_KEY, json.dumps(vendor_data), ex=300
    )  # Cache the serialized vendor list for 5 minutes.

    return vendor_data  # Return the fresh serialized vendor list.


def get_vendor_by_id_service(
    db: Session, vendor_id: int
):  # Define the service that fetches one active vendor by ID.
    return get_vendor_by_id(
        db, vendor_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_vendor_service(
    db: Session, vendor: VendorCreate
):  # Define the service that creates a new vendor.
    new_vendor = create_vendor(
        db, vendor
    )  # Persist the new vendor through the CRUD layer.
    commit_or_rollback(
        db, [new_vendor]
    )  # Commit the vendor creation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached vendor list because the data changed.
    return new_vendor  # Return the created vendor.


def update_vendor_service(
    db: Session, vendor_id: int, vendor: VendorCreate
):  # Define the service that updates an existing vendor.
    updated_vendor = update_vendor(
        db, vendor_id, vendor
    )  # Persist the vendor changes through the CRUD layer.
    if updated_vendor:
        commit_or_rollback(
            db, [updated_vendor]
        )  # Commit the vendor update as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached vendor list because the data changed.
    return updated_vendor  # Return the updated vendor or None if it was not found.


def delete_vendor_service(
    db: Session, vendor_id: int
):  # Define the service that soft deletes a vendor.
    deleted_vendor = delete_vendor(
        db, vendor_id
    )  # Perform the soft delete through the CRUD layer.
    if deleted_vendor:
        commit_or_rollback(
            db, [deleted_vendor]
        )  # Commit the soft delete as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached vendor list because the data changed.
    return deleted_vendor  # Return the deleted vendor or None if it was not found.


def restore_vendor_service(
    db: Session, vendor_id: int
):  # Define the service that restores a soft-deleted vendor.
    vendor = (
        db.query(Vendor).filter(Vendor.id == vendor_id).first()
    )  # Read the vendor directly so deleted rows can also be found.

    if not vendor:  # Check whether the vendor exists at all.
        return None  # Return None when there is nothing to restore.

    vendor.is_deleted = False  # Clear the soft-delete flag to restore the vendor.
    commit_or_rollback(db, [vendor])  # Commit the restore operation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached vendor list because the data changed.
    return vendor  # Return the restored vendor.
