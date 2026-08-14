from sqlalchemy import (
    and_,  # Import and_ so optional store-scoped join conditions stay readable.
    case,  # Import case so allocated and unallocated stock totals can be split.
    func,  # Import SQL aggregation helpers for inventory totals.
    or_,  # Import or_ so one search term can match multiple fields.
)
from sqlalchemy.orm import Session  # Import Session for ORM read/write operations.

from app.models.inventory import (
    Inventory,  # Import Inventory so product search can include current stock totals.
)
from app.models.product import Product  # Import the actual sellable product model.
from app.models.product_type import (
    ProductType,  # Import ProductType so keyword search can match generic item types too.
)
from app.schemas.product import (
    ProductCreate,
)  # Import validated payload shape for product writes.


def create_product(
    db: Session, product: ProductCreate
):  # Build a new product row inside the current transaction.
    db_product = Product(
        **product.model_dump()
    )  # Convert the validated schema into an ORM entity.
    db.add(db_product)  # Register the new product with the current session.
    db.flush()  # Flush so downstream service logic can use the generated ID before commit.
    return db_product  # Return the uncommitted ORM object to the service layer.


def get_products(
    db: Session,
):  # Return all active products for list-style API responses.
    return (
        db.query(Product).filter(Product.is_deleted.is_(False)).all()
    )  # Exclude soft-deleted products from normal reads.


def get_product_by_id(
    db: Session, product_id: int
):  # Fetch one active product by its primary key.
    return (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.is_deleted.is_(False),
        )
        .first()
    )  # Return None when the product does not exist or has been soft deleted.


def search_products(
    db: Session, keyword: str, store_id: int | None = None
):  # Search products lexically and include stock summaries.
    pattern = f"%{keyword.strip()}%"  # Build a case-insensitive wildcard pattern for ILIKE matching.

    inventory_join_condition = (
        Inventory.product_id == Product.id
    )  # Start with the base product-to-inventory join rule.
    if (
        store_id is not None
    ):  # Narrow the join when the caller wants results for one store only.
        inventory_join_condition = and_(
            inventory_join_condition, Inventory.store_id == store_id
        )  # Keep inventory totals scoped to the requested store.

    return (
        db.query(
            Product.id.label(
                "id"
            ),  # Return the product ID for frontend actions and navigation.
            Product.name.label("name"),  # Return the product name shown to the user.
            Product.barcode.label(
                "barcode"
            ),  # Return the barcode for quick scan-based actions.
            Product.unit.label("unit"),  # Return the unit of measure for the product.
            Product.product_type_id.label(
                "product_type_id"
            ),  # Return the linked generic product-type ID.
            ProductType.name.label(
                "product_type_name"
            ),  # Return the readable product-type label.
            func.coalesce(func.sum(Inventory.quantity), 0).label(
                "total_inventory"
            ),  # Sum all inventory rows that match the product/store filter.
            func.coalesce(
                func.sum(
                    case((Inventory.status == "allocated", Inventory.quantity), else_=0)
                ),
                0,
            ).label(
                "allocated_inventory"
            ),  # Sum only stock already placed into compartments.
            func.coalesce(
                func.sum(
                    case(
                        (Inventory.status == "unallocated", Inventory.quantity), else_=0
                    )
                ),
                0,
            ).label(
                "unallocated_inventory"
            ),  # Sum stock that has entered the store but is not placed yet.
        )
        .join(
            ProductType, Product.product_type_id == ProductType.id
        )  # Join ProductType so the search can match and return generic item names too.
        .outerjoin(
            Inventory, inventory_join_condition
        )  # Join inventory optionally so products without stock still appear in search results.
        .filter(
            Product.is_deleted.is_(
                False
            ),  # Hide soft-deleted products from normal search results.
            ProductType.is_deleted.is_(
                False
            ),  # Hide products that belong to soft-deleted product types.
            or_(
                Product.name.ilike(
                    pattern
                ),  # Match product name keywords like "soap" or "ice cream".
                Product.barcode.ilike(
                    pattern
                ),  # Match barcode fragments for fast exact-ish lookup.
                ProductType.name.ilike(
                    pattern
                ),  # Match the generic product type such as "milk" or "tablet".
            ),
        )
        .group_by(
            Product.id,
            Product.name,
            Product.barcode,
            Product.unit,
            Product.product_type_id,
            ProductType.name,
        )  # Group so inventory sums are computed per product.
        .order_by(
            Product.name.asc()
        )  # Return results in a stable human-friendly order.
        .all()  # Execute the search query and return every matching product summary row.
    )


def update_product(
    db: Session, product_id: int, updated_data: ProductCreate
):  # Mutate an existing product without committing yet.
    db_product = get_product_by_id(
        db, product_id
    )  # Read the current active product row first.

    if not db_product:  # Stop early when the target product does not exist.
        return None  # Let the service layer decide how to respond.

    db_product.name = updated_data.name  # Replace the user-facing product name.
    db_product.barcode = (
        updated_data.barcode
    )  # Replace the barcode used for fast billing lookup.
    db_product.unit = (
        updated_data.unit
    )  # Replace the product unit such as piece, bottle, or packet.
    db_product.product_type_id = (
        updated_data.product_type_id
    )  # Keep the product linked to its generic product type.
    return db_product  # Return the mutated row for one service-level commit.


def delete_product(
    db: Session, product_id: int
):  # Soft delete a product so history can still reference it.
    db_product = get_product_by_id(
        db, product_id
    )  # Read the active product before marking it deleted.

    if not db_product:  # Stop early when the target product does not exist.
        return None  # Let the service layer handle the missing row.

    db_product.is_deleted = True  # Hide the product from normal reads without removing historical references.
    return db_product  # Return the mutated row for one service-level commit.
