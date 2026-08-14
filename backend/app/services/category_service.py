import json  # Import json so cached category data can be serialized and deserialized.

from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.core.redis import redis_client  # Import the shared Redis client for caching.
from app.crud.category import (
    create_category,  # Import category creation CRUD function.
    delete_category,  # Import category soft-delete CRUD function.
    get_categories,  # Import category list CRUD function.
    get_category_by_id,  # Import single-category fetch CRUD function.
    update_category,  # Import category update CRUD function.
)
from app.models.category import (
    Category,  # Import Category model so restore can query deleted rows too.
)
from app.schemas.category import (
    CategoryCreate,
)  # Import CategoryCreate schema for input typing.
from app.services.transaction_service import commit_or_rollback

CACHE_KEY = "categories"  # Define the Redis cache key used for the category list.


def get_categories_service(
    db: Session,
):  # Define the service that returns all active categories.
    cached_categories = redis_client.get(
        CACHE_KEY
    )  # Try to read the category list from Redis first.

    if cached_categories:  # Check whether cached data was found.
        return json.loads(
            cached_categories
        )  # Return the cached JSON payload as Python data.

    categories = get_categories(db)  # Read the active category list from the database.

    category_data = [  # Build a clean response-friendly list for caching and API use.
        {  # Start one serialized category dictionary.
            "id": category.id,  # Include the category ID.
            "name": category.name,  # Include the category name.
        }  # Finish the serialized category dictionary.
        for category in categories  # Repeat for every category returned from the database.
    ]  # Finish the serialized category list.

    redis_client.set(
        CACHE_KEY, json.dumps(category_data), ex=300
    )  # Cache the serialized category list for 5 minutes.

    return category_data  # Return the fresh serialized category list.


def get_category_by_id_service(
    db: Session, category_id: int
):  # Define the service that fetches one active category by ID.
    return get_category_by_id(
        db, category_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_category_service(
    db: Session, category: CategoryCreate
):  # Define the service that creates a new category.
    new_category = create_category(
        db, category
    )  # Persist the new category through the CRUD layer.
    commit_or_rollback(
        db, [new_category]
    )  # Commit the category creation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached category list because the data changed.
    return new_category  # Return the created category.


def update_category_service(
    db: Session, category_id: int, category: CategoryCreate
):  # Define the service that updates an existing category.
    updated_category = update_category(
        db, category_id, category
    )  # Persist the category changes through the CRUD layer.
    if updated_category:
        commit_or_rollback(
            db, [updated_category]
        )  # Commit the category update as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached category list because the data changed.
    return updated_category  # Return the updated category or None if it was not found.


def delete_category_service(
    db: Session, category_id: int
):  # Define the service that soft deletes a category.
    deleted_category = delete_category(
        db, category_id
    )  # Perform the soft delete through the CRUD layer.
    if deleted_category:
        commit_or_rollback(
            db, [deleted_category]
        )  # Commit the soft delete as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached category list because the data changed.
    return deleted_category  # Return the deleted category or None if it was not found.


def restore_category_service(
    db: Session, category_id: int
):  # Define the service that restores a soft-deleted category.
    category = (
        db.query(Category).filter(Category.id == category_id).first()
    )  # Read the category directly so deleted rows can also be found.

    if not category:  # Check whether the category exists at all.
        return None  # Return None when there is nothing to restore.

    category.is_deleted = False  # Clear the soft-delete flag to restore the category.
    commit_or_rollback(
        db, [category]
    )  # Commit the restore operation as one transaction.
    redis_client.delete(
        CACHE_KEY
    )  # Invalidate the cached category list because the data changed.
    return category  # Return the restored category.
