from sqlalchemy.orm import Session  # Import Session for ORM read/write operations.

from app.models.category import (
    Category,  # Import Category so category-linked reads can ignore deleted categories too.
)
from app.models.category_product_type import (
    CategoryProductType,  # Import the mapping table between categories and product types.
)
from app.models.product_type import (
    ProductType,
)  # Import the generic product-type model.
from app.schemas.product_type import (
    ProductTypeCreate,  # Import validated payload shape for product-type writes.
)


def create_product_type(
    db: Session, product_type: ProductTypeCreate
):  # Build a new product type inside the current transaction.
    db_product_type = ProductType(
        **product_type.model_dump()
    )  # Convert the validated schema into an ORM entity.
    db.add(db_product_type)  # Register the new product type with the current session.
    db.flush()  # Flush so later logic can use the generated ID before commit.
    return db_product_type  # Return the uncommitted ORM object to the service layer.


def get_product_types(
    db: Session,
):  # Return all active product types for master-data screens.
    return (
        db.query(ProductType).filter(ProductType.is_deleted.is_(False)).all()
    )  # Exclude soft-deleted product types from normal reads.


def get_product_types_by_category(
    db: Session, category_id: int
):  # Return active product types linked to one active category.
    return (
        db.query(ProductType)
        .join(
            CategoryProductType, CategoryProductType.product_type_id == ProductType.id
        )  # Walk through the mapping table.
        .join(
            Category, Category.id == CategoryProductType.category_id
        )  # Join category so deleted categories can be filtered out.
        .filter(
            CategoryProductType.category_id
            == category_id,  # Keep only rows for the requested category.
            ProductType.is_deleted.is_(
                False
            ),  # Hide deleted product types from the result.
            Category.is_deleted.is_(
                False
            ),  # Ignore mappings that belong to deleted categories.
        )
        .all()  # Return all matching generic item types for that category.
    )


def get_product_type_by_id(
    db: Session, product_type_id: int
):  # Fetch one active product type by its primary key.
    return (
        db.query(ProductType)
        .filter(
            ProductType.id == product_type_id,
            ProductType.is_deleted.is_(False),
        )
        .first()
    )  # Return None when the product type does not exist or is deleted.


def update_product_type(
    db: Session, product_type_id: int, updated_data: ProductTypeCreate
):  # Mutate an existing product type without committing yet.
    db_product_type = get_product_type_by_id(
        db, product_type_id
    )  # Read the current active product type first.

    if not db_product_type:  # Stop early when the target row does not exist.
        return None  # Let the service layer decide how to respond.

    db_product_type.name = updated_data.name  # Replace the generic product-type label.
    return db_product_type  # Return the mutated row for one service-level commit.


def delete_product_type(
    db: Session, product_type_id: int
):  # Soft delete a product type while preserving history.
    db_product_type = get_product_type_by_id(
        db, product_type_id
    )  # Read the active product type before marking it deleted.

    if not db_product_type:  # Stop early when the target row does not exist.
        return None  # Let the service layer handle the missing row.

    db_product_type.is_deleted = (
        True  # Hide the product type from normal reads without removing linked history.
    )
    return db_product_type  # Return the mutated row for one service-level commit.
