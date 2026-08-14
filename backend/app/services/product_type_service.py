import json  # Import json so cached product-type lists can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import (
    redis_client,
)  # Import the shared Redis client for master-data caching.
from app.crud.product_type import (
    create_product_type,  # Import product-type creation CRUD function.
    delete_product_type,  # Import product-type soft-delete CRUD function.
    get_product_type_by_id,  # Import single product-type fetch CRUD function.
    get_product_types,  # Import full product-type list CRUD function.
    get_product_types_by_category,  # Import category-filtered product-type lookup.
    update_product_type,  # Import product-type update CRUD function.
)
from app.models.product_type import (
    ProductType,  # Import ProductType so restore can query deleted rows too.
)
from app.schemas.product_type import (
    ProductTypeCreate,  # Import ProductTypeCreate schema for input typing.
)
from app.services.transaction_service import (
    commit_or_rollback,  # Import the shared commit/rollback helper.
)

CACHE_KEY = (
    "product_types"  # Define the Redis cache key used for product-type list reads.
)


def get_product_types_service(
    db: Session,
):  # Return all active product types with Redis caching.
    cached_product_types = redis_client.get(
        CACHE_KEY
    )  # Try Redis before querying PostgreSQL.

    if cached_product_types:  # Reuse cached data when available.
        return json.loads(
            cached_product_types
        )  # Convert cached JSON back into Python data.

    product_types = get_product_types(
        db
    )  # Read the active product-type list from the database.
    product_type_data = [
        {"id": product_type.id, "name": product_type.name}
        for product_type in product_types
    ]  # Serialize a lightweight list payload.
    redis_client.set(
        CACHE_KEY, json.dumps(product_type_data), ex=300
    )  # Cache the product-type list for 5 minutes.
    return product_type_data  # Return the fresh serialized product-type list.


def get_product_types_by_category_service(
    db: Session, category_id: int
):  # Return active product types for one category with category-scoped caching.
    category_cache_key = f"product_types:category_{category_id}"  # Build a cache key for one category's assortment.
    cached_product_types = redis_client.get(
        category_cache_key
    )  # Try Redis before querying PostgreSQL.

    if cached_product_types:  # Reuse cached data when available.
        return json.loads(
            cached_product_types
        )  # Convert cached JSON back into Python data.

    product_types = get_product_types_by_category(
        db, category_id
    )  # Read the category-linked product types from the database.
    product_type_data = [
        {"id": product_type.id, "name": product_type.name}
        for product_type in product_types
    ]  # Serialize a lightweight list payload.
    redis_client.set(
        category_cache_key, json.dumps(product_type_data), ex=300
    )  # Cache the category-specific list for 5 minutes.
    return product_type_data  # Return the fresh serialized category-specific list.


def get_product_type_by_id_service(
    db: Session, product_type_id: int
):  # Fetch one active product type by ID.
    return get_product_type_by_id(
        db, product_type_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_product_type_service(
    db: Session, product_type: ProductTypeCreate
):  # Create a new product type and commit it atomically.
    new_product_type = create_product_type(
        db, product_type
    )  # Build the product type inside the current transaction.
    commit_or_rollback(
        db, [new_product_type]
    )  # Commit once so the create operation is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the global product-type cache because the data changed.
    return new_product_type  # Return the committed product-type row.


def update_product_type_service(
    db: Session, product_type_id: int, product_type: ProductTypeCreate
):  # Update an existing product type and commit it atomically.
    updated_product_type = update_product_type(
        db, product_type_id, product_type
    )  # Apply the mutation inside the current transaction.
    if updated_product_type:  # Only commit when the target row actually existed.
        commit_or_rollback(
            db, [updated_product_type]
        )  # Commit once so the update is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the global product-type cache because the data may have changed.
    return updated_product_type  # Return the updated row or None if it was not found.


def delete_product_type_service(
    db: Session, product_type_id: int
):  # Soft delete a product type and commit it atomically.
    deleted_product_type = delete_product_type(
        db, product_type_id
    )  # Mark the row deleted inside the current transaction.
    if deleted_product_type:  # Only commit when the target row actually existed.
        commit_or_rollback(
            db, [deleted_product_type]
        )  # Commit once so the soft delete is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the global product-type cache because the data changed.
    return deleted_product_type  # Return the deleted row or None if it was not found.


def restore_product_type_service(
    db: Session, product_type_id: int
):  # Restore a previously soft-deleted product type.
    product_type = (
        db.query(ProductType).filter(ProductType.id == product_type_id).first()
    )  # Read directly so deleted rows can be found too.

    if not product_type:  # Stop early when there is nothing to restore.
        return None  # Let the route layer turn this into a 404 if needed.

    product_type.is_deleted = (
        False  # Clear the soft-delete flag to make the row active again.
    )
    commit_or_rollback(
        db, [product_type]
    )  # Commit once so the restore is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the global product-type cache because the data changed.

    return product_type  # Return the restored product-type row.
