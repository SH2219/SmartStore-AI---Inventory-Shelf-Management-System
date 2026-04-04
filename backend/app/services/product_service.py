import json  # Import json so cached product data can be serialized and deserialized.
from sqlalchemy.orm import Session  # Import Session for database transaction typing.
from app.core.redis import redis_client  # Import the shared Redis client for caching.
from app.crud.product import create_product  # Import product creation CRUD function.
from app.crud.product import delete_product  # Import product soft-delete CRUD function.
from app.crud.product import get_product_by_id  # Import single-product fetch CRUD function.
from app.crud.product import get_products  # Import product list CRUD function.
from app.crud.product import update_product  # Import product update CRUD function.
from app.models.product import Product  # Import Product model for restore logic.
from app.schemas.product import ProductCreate  # Import ProductCreate schema for input typing.

CACHE_KEY = "products"  # Define the Redis cache key used for the product list.


def get_products_service(db: Session):  # Define the service that returns all active products.
    cached_products = redis_client.get(CACHE_KEY)  # Try to read the product list from Redis first.

    if cached_products:  # Check whether cached data was found.
        return json.loads(cached_products)  # Return the cached JSON payload as Python data.

    products = get_products(db)  # Read the active product list from the database.

    product_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized product dictionary.
            "id": product.id,  # Include the product ID.
            "name": product.name,  # Include the product name.
            "barcode": product.barcode,  # Include the barcode for scans and lookup.
            "unit": product.unit,  # Include the unit of measure.
            "category_id": product.category_id,  # Include the related category ID.
        }  # Finish the serialized product dictionary.
        for product in products  # Repeat for every product returned from the database.
    ]  # Finish the serialized product list.

    redis_client.set(CACHE_KEY, json.dumps(product_data), ex=300)  # Cache the serialized product list for 5 minutes.

    return product_data  # Return the fresh serialized product list.


def get_product_by_id_service(db: Session, product_id: int):  # Define the service that fetches one product by ID.
    return get_product_by_id(db, product_id)  # Delegate the single-record lookup to the CRUD layer.


def create_product_service(db: Session, product: ProductCreate):  # Define the service that creates a new product.
    new_product = create_product(db, product)  # Persist the new product through the CRUD layer.
    redis_client.delete(CACHE_KEY)  # Invalidate the cached product list because the data changed.
    return new_product  # Return the created product.


def update_product_service(db: Session, product_id: int, product: ProductCreate):  # Define the service that updates an existing product.
    updated_product = update_product(db, product_id, product)  # Persist the product changes through the CRUD layer.
    redis_client.delete(CACHE_KEY)  # Invalidate the cached product list because the data changed.
    return updated_product  # Return the updated product or None if it was not found.


def delete_product_service(db: Session, product_id: int):  # Define the service that soft deletes a product.
    deleted_product = delete_product(db, product_id)  # Perform the soft delete through the CRUD layer.
    redis_client.delete(CACHE_KEY)  # Invalidate the cached product list because the data changed.
    return deleted_product  # Return the deleted product or None if it was not found.


def restore_product_service(db: Session, product_id: int):  # Define the service that restores a soft-deleted product.
    product = db.query(Product).filter(Product.id == product_id).first()  # Read the product directly so deleted rows can also be found.

    if not product:  # Check whether the product exists at all.
        return None  # Return None when there is nothing to restore.

    product.is_deleted = False  # Clear the soft-delete flag to restore the product.
    db.commit()  # Commit the restore operation to the database.
    db.refresh(product)  # Refresh the product instance with the committed state.
    redis_client.delete(CACHE_KEY)  # Invalidate the cached product list because the data changed.

    return product  # Return the restored product.
