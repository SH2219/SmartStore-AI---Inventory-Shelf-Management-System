import json  # Import json so cached inventory data can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import redis_client  # Import the shared Redis client for caching.
from app.crud.inventory import (
    create_inventory,  # Import inventory create-or-update CRUD function.
    delete_inventory,  # Import inventory deletion CRUD function.
    get_inventory,  # Import inventory list CRUD function.
    get_inventory_by_id,  # Import single-inventory fetch CRUD function.
    get_inventory_by_status,  # Import status-filtered inventory CRUD function.
    get_inventory_by_store,  # Import store-scoped inventory CRUD function.
    update_inventory,  # Import inventory update CRUD function.
)
from app.schemas.inventory import (
    InventoryCreate,
)  # Import InventoryCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback

CACHE_KEY = "inventory"  # Define the Redis cache key used for the full inventory list.


def get_inventory_service(
    db: Session,
):  # Define the service that returns all inventory rows.
    cached_inventory = redis_client.get(
        CACHE_KEY
    )  # Try to read the inventory list from Redis first.

    if cached_inventory:  # Check whether cached data was found.
        return json.loads(
            cached_inventory
        )  # Return the cached JSON payload as Python data.

    inventory_items = get_inventory(db)  # Read the inventory list from the database.

    inventory_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized inventory dictionary.
            "id": item.id,  # Include the inventory row ID.
            "store_id": item.store_id,  # Include the related store ID.
            "product_id": item.product_id,  # Include the related product ID.
            "compartment_id": item.compartment_id,  # Include the related compartment ID.
            "quantity": item.quantity,  # Include the stock quantity.
            "status": item.status,  # Include whether the stock is allocated or unallocated.
        }  # Finish the serialized inventory dictionary.
        for item in inventory_items  # Repeat for every inventory row returned from the database.
    ]  # Finish the serialized inventory list.

    redis_client.set(
        CACHE_KEY, json.dumps(inventory_data), ex=300
    )  # Cache the serialized inventory list for 5 minutes.
    return inventory_data  # Return the fresh serialized inventory list.


def get_inventory_by_id_service(
    db: Session, inventory_id: int
):  # Define the service that fetches one inventory row by ID.
    return get_inventory_by_id(
        db, inventory_id
    )  # Delegate the single-record lookup to the CRUD layer.


def get_inventory_by_store_service(
    db: Session, store_id: int
):  # Define the service that returns inventory for one store.
    store_cache_key = (
        f"inventory:store_{store_id}"  # Build a store-specific Redis cache key.
    )
    cached_inventory = redis_client.get(
        store_cache_key
    )  # Try to read the store inventory list from Redis first.

    if cached_inventory:  # Check whether cached data was found.
        return json.loads(
            cached_inventory
        )  # Return the cached JSON payload as Python data.

    inventory_items = get_inventory_by_store(
        db, store_id
    )  # Read the store-scoped inventory list from the database.

    inventory_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized inventory dictionary.
            "id": item.id,  # Include the inventory row ID.
            "store_id": item.store_id,  # Include the related store ID.
            "product_id": item.product_id,  # Include the related product ID.
            "compartment_id": item.compartment_id,  # Include the related compartment ID.
            "quantity": item.quantity,  # Include the stock quantity.
            "status": item.status,  # Include whether the stock is allocated or unallocated.
        }  # Finish the serialized inventory dictionary.
        for item in inventory_items  # Repeat for every inventory row returned from the database.
    ]  # Finish the serialized inventory list.

    redis_client.set(
        store_cache_key, json.dumps(inventory_data), ex=300
    )  # Cache the serialized store inventory list for 5 minutes.
    return inventory_data  # Return the fresh serialized store inventory list.


def get_inventory_by_status_service(
    db: Session, store_id: int, status: str
):  # Define the service that returns inventory for one store filtered by allocation status.
    status_cache_key = f"inventory:store_{store_id}:status_{status}"  # Build a status-specific Redis cache key.
    cached_inventory = redis_client.get(
        status_cache_key
    )  # Try to read the status-filtered inventory list from Redis first.

    if cached_inventory:  # Check whether cached data was found.
        return json.loads(
            cached_inventory
        )  # Return the cached JSON payload as Python data.

    inventory_items = get_inventory_by_status(
        db, store_id, status
    )  # Read the status-filtered inventory list from the database.

    inventory_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized inventory dictionary.
            "id": item.id,  # Include the inventory row ID.
            "store_id": item.store_id,  # Include the related store ID.
            "product_id": item.product_id,  # Include the related product ID.
            "compartment_id": item.compartment_id,  # Include the related compartment ID.
            "quantity": item.quantity,  # Include the stock quantity.
            "status": item.status,  # Include whether the stock is allocated or unallocated.
        }  # Finish the serialized inventory dictionary.
        for item in inventory_items  # Repeat for every inventory row returned from the database.
    ]  # Finish the serialized inventory list.

    redis_client.set(
        status_cache_key, json.dumps(inventory_data), ex=300
    )  # Cache the serialized status-filtered inventory list for 5 minutes.
    return inventory_data  # Return the fresh serialized status-filtered inventory list.


def create_inventory_service(
    db: Session, inventory: InventoryCreate
):  # Define the service that creates or increments inventory.
    inventory_item = create_inventory(
        db, inventory
    )  # Delegate the create-or-update operation to the CRUD layer.
    commit_or_rollback(
        db, [inventory_item]
    )  # Commit the inventory mutation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the full inventory cache because the data changed.
    redis_client.delete(
        f"inventory:store_{inventory.store_id}"
    )  # Invalidate the store-scoped inventory cache because the data changed.
    redis_client.delete(
        f"inventory:store_{inventory.store_id}:status_allocated"
    )  # Invalidate the allocated inventory cache because the data changed.
    redis_client.delete(
        f"inventory:store_{inventory.store_id}:status_unallocated"
    )  # Invalidate the unallocated inventory cache because the data changed.
    return inventory_item  # Return the created or updated inventory row.


def update_inventory_service(
    db: Session, inventory_id: int, inventory: InventoryCreate
):  # Define the service that replaces an existing inventory row.
    existing_inventory = get_inventory_by_id(
        db, inventory_id
    )  # Read the current inventory row so the old store cache can be invalidated too.
    old_store_id = (
        existing_inventory.store_id if existing_inventory else None
    )  # Snapshot the old store ID before the row can be mutated.
    updated_inventory = update_inventory(
        db, inventory_id, inventory
    )  # Delegate the update operation to the CRUD layer.

    if (
        old_store_id is not None
    ):  # Check whether the inventory row existed before the update.
        redis_client.delete(
            f"inventory:store_{old_store_id}"
        )  # Invalidate the old store-scoped inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{old_store_id}:status_allocated"
        )  # Invalidate the old store's allocated inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{old_store_id}:status_unallocated"
        )  # Invalidate the old store's unallocated inventory cache because the data changed.

    if updated_inventory:  # Check whether the update actually succeeded.
        commit_or_rollback(
            db, [updated_inventory]
        )  # Commit the inventory update as one transaction.
        redis_client.delete(
            CACHE_KEY
        )  # Invalidate the full inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{updated_inventory.store_id}"
        )  # Invalidate the new store-scoped inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{updated_inventory.store_id}:status_allocated"
        )  # Invalidate the new store's allocated inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{updated_inventory.store_id}:status_unallocated"
        )  # Invalidate the new store's unallocated inventory cache because the data changed.

    return updated_inventory  # Return the updated inventory row or None if it was not found.


def delete_inventory_service(
    db: Session, inventory_id: int
):  # Define the service that deletes an inventory row.
    inventory_item = delete_inventory(
        db, inventory_id
    )  # Delegate the delete operation to the CRUD layer.

    if inventory_item:  # Check whether an inventory row was actually deleted.
        commit_or_rollback(db)  # Commit the delete as one transaction.
        redis_client.delete(
            CACHE_KEY
        )  # Invalidate the full inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{inventory_item.store_id}"
        )  # Invalidate the related store inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{inventory_item.store_id}:status_allocated"
        )  # Invalidate the related store's allocated inventory cache because the data changed.
        redis_client.delete(
            f"inventory:store_{inventory_item.store_id}:status_unallocated"
        )  # Invalidate the related store's unallocated inventory cache because the data changed.

    return (
        inventory_item  # Return the deleted inventory row or None if it was not found.
    )
