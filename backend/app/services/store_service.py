import json  # Import json so cached store data can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import redis_client  # Import the shared Redis client for caching.
from app.crud.store import (
    create_store,  # Import store creation CRUD function.
    delete_store,  # Import store soft-delete CRUD function.
    get_store_by_id,  # Import single-store fetch CRUD function.
    get_stores,  # Import store list CRUD function.
    update_store,  # Import store update CRUD function.
)
from app.models.store import (
    Store,
)  # Import Store model so restore can query deleted rows too.
from app.schemas.store import StoreCreate  # Import StoreCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback

CACHE_KEY = "stores"  # Define the Redis cache key used for the store list.


def get_stores_service(
    db: Session,
):  # Define the service that returns all active stores.
    cached_stores = redis_client.get(
        CACHE_KEY
    )  # Try to read the store list from Redis first.

    if cached_stores:  # Check whether cached data was found.
        return json.loads(
            cached_stores
        )  # Return the cached JSON payload as Python data.

    stores = get_stores(db)  # Read the active store list from the database.

    store_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized store dictionary.
            "id": store.id,  # Include the store ID.
            "name": store.name,  # Include the store name.
            "location": store.location,  # Include the optional store location.
        }  # Finish the serialized store dictionary.
        for store in stores  # Repeat for every store returned from the database.
    ]  # Finish the serialized store list.

    redis_client.set(
        CACHE_KEY, json.dumps(store_data), ex=300
    )  # Cache the serialized store list for 5 minutes.

    return store_data  # Return the fresh serialized store list.


def get_store_by_id_service(
    db: Session, store_id: int
):  # Define the service that fetches one active store by ID.
    return get_store_by_id(
        db, store_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_store_service(
    db: Session, store: StoreCreate
):  # Define the service that creates a new store.
    new_store = create_store(db, store)  # Persist the new store through the CRUD layer.
    commit_or_rollback(db, [new_store])  # Commit the store creation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached store list because the data changed.
    return new_store  # Return the created store.


def update_store_service(
    db: Session, store_id: int, store: StoreCreate
):  # Define the service that updates an existing store.
    updated_store = update_store(
        db, store_id, store
    )  # Persist the store changes through the CRUD layer.
    if updated_store:
        commit_or_rollback(
            db, [updated_store]
        )  # Commit the store update as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached store list because the data changed.
    return updated_store  # Return the updated store or None if it was not found.


def delete_store_service(
    db: Session, store_id: int
):  # Define the service that soft deletes a store.
    deleted_store = delete_store(
        db, store_id
    )  # Perform the soft delete through the CRUD layer.
    if deleted_store:
        commit_or_rollback(
            db, [deleted_store]
        )  # Commit the soft delete as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached store list because the data changed.
    return deleted_store  # Return the deleted store or None if it was not found.


def restore_store_service(
    db: Session, store_id: int
):  # Define the service that restores a soft-deleted store.
    store = (
        db.query(Store).filter(Store.id == store_id).first()
    )  # Read the store directly so deleted rows can also be found.

    if not store:  # Check whether the store exists at all.
        return None  # Return None when there is nothing to restore.

    store.is_deleted = False  # Clear the soft-delete flag to restore the store.
    commit_or_rollback(db, [store])  # Commit the restore operation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached store list because the data changed.
    return store  # Return the restored store.
