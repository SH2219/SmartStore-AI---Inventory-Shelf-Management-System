import json  # Import json so cached product lists can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import (
    redis_client,
)  # Import the shared Redis client for product list caching.
from app.crud.product import (
    create_product,  # Import product creation CRUD function.
    delete_product,  # Import product soft-delete CRUD function.
    get_product_by_id,  # Import single-product fetch CRUD function.
    get_products,  # Import product list CRUD function.
    search_products,  # Import lexical product search with inventory summaries.
    update_product,  # Import product update CRUD function.
)
from app.models.product import (
    Product,
)  # Import Product so restore can query deleted rows too.
from app.schemas.product import (
    ProductCreate,
)  # Import ProductCreate schema for input typing.
from app.services.transaction_service import (
    commit_or_rollback,  # Import the shared commit/rollback helper.
)

CACHE_KEY = "products"  # Define the Redis cache key used for product list reads.


def get_products_service(db: Session):  # Return all active products with Redis caching.
    cached_products = redis_client.get(
        CACHE_KEY
    )  # Try Redis before querying PostgreSQL.

    if cached_products:  # Reuse cached data when available.
        return json.loads(cached_products)  # Convert cached JSON back into Python data.

    products = get_products(db)  # Read the active product list from the database.

    product_data = [  # Build a response-friendly payload for caching and API use.
        {
            "id": product.id,
            "name": product.name,
            "barcode": product.barcode,
            "unit": product.unit,
            "product_type_id": product.product_type_id,
        }
        for product in products
    ]

    redis_client.set(
        CACHE_KEY, json.dumps(product_data), ex=300
    )  # Cache the product list for 5 minutes.

    return product_data  # Return the fresh serialized product list.


def get_product_by_id_service(
    db: Session, product_id: int
):  # Fetch one active product by ID.
    return get_product_by_id(
        db, product_id
    )  # Delegate the single-record lookup to the CRUD layer.


def search_products_service(
    db: Session, keyword: str, store_id: int | None = None
):  # Search products by keyword and include current stock totals.
    return search_products(
        db, keyword, store_id
    )  # Delegate lexical search and inventory aggregation to the CRUD layer.


def create_product_service(
    db: Session, product: ProductCreate
):  # Create a new product and commit it atomically.
    new_product = create_product(
        db, product
    )  # Build the product inside the current transaction.
    commit_or_rollback(
        db, [new_product]
    )  # Commit once so the product is either fully saved or fully rolled back.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the product list cache because the data changed.
    return new_product  # Return the committed product row.


def update_product_service(
    db: Session, product_id: int, product: ProductCreate
):  # Update an existing product and commit it atomically.
    updated_product = update_product(
        db, product_id, product
    )  # Apply the product mutation inside the current transaction.
    if updated_product:  # Only commit when the target product actually existed.
        commit_or_rollback(
            db, [updated_product]
        )  # Commit once so the product update is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the product list cache because the data may have changed.
    return updated_product  # Return the updated product or None if it was not found.


def delete_product_service(
    db: Session, product_id: int
):  # Soft delete a product and commit it atomically.
    deleted_product = delete_product(
        db, product_id
    )  # Mark the product deleted inside the current transaction.
    if deleted_product:  # Only commit when the target product actually existed.
        commit_or_rollback(
            db, [deleted_product]
        )  # Commit once so the soft delete is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the product list cache because the data changed.
    return deleted_product  # Return the deleted product or None if it was not found.


def restore_product_service(
    db: Session, product_id: int
):  # Restore a previously soft-deleted product.
    product = (
        db.query(Product).filter(Product.id == product_id).first()
    )  # Read directly so deleted rows can be found too.

    if not product:  # Stop early when there is nothing to restore.
        return None  # Let the route layer turn this into a 404 if needed.

    product.is_deleted = (
        False  # Clear the soft-delete flag to make the product active again.
    )
    commit_or_rollback(db, [product])  # Commit once so the restore is all-or-nothing.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the product list cache because the data changed.

    return product  # Return the restored product.
