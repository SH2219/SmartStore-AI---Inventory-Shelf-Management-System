from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.category_product_type import CategoryProductType
from app.models.product_type import ProductType

# Developer-defined master categories that should always exist in the system.
DEFAULT_CATEGORIES = [
    "Supermart",
    "Medical",
    "Wine Shop",
    "Clothing",
    "Stationery",
]

# Developer-defined master product types that should always exist in the system.
DEFAULT_PRODUCT_TYPES = [
    "Milk",
    "Juice",
    "Candy",
    "Ice Cream",
    "Cold Drink",
    "Energy Drink",
    "Tablet",
    "Syrup",
    "Ointment",
    "Wine",
    "Beer",
    "Whiskey",
    "Men Shirt",
    "Women Dress",
    "Jeans",
    "Notebook",
    "Pen",
    "Pencil",
]

# Developer-defined mapping of which product types appear under which category.
DEFAULT_CATEGORY_PRODUCT_TYPES = {
    "Supermart": ["Milk", "Juice", "Candy", "Ice Cream", "Cold Drink", "Energy Drink"],
    "Medical": ["Tablet", "Syrup", "Ointment"],
    "Wine Shop": ["Wine", "Beer", "Whiskey"],
    "Clothing": ["Men Shirt", "Women Dress", "Jeans"],
    "Stationery": ["Notebook", "Pen", "Pencil"],
}


def seed_master_data(db: Session) -> None:
    # Ensure all predefined categories exist before category/product-type mappings are processed.
    categories_by_name = _seed_categories(db)

    # Ensure all predefined product types exist before mapping rows are processed.
    product_types_by_name = _seed_product_types(db)

    # Ensure category/product-type mappings exist for the current UI flow.
    _seed_category_product_types(db, categories_by_name, product_types_by_name)


def _seed_categories(db: Session) -> dict[str, Category]:
    # Build a category lookup keyed by name so mapping rows can be created later.
    categories_by_name: dict[str, Category] = {}

    for category_name in DEFAULT_CATEGORIES:
        category = db.query(Category).filter(Category.name == category_name).first()

        if category is None:
            category = Category(name=category_name)
            db.add(category)
            db.flush()
        elif category.is_deleted:
            category.is_deleted = False
            db.flush()

        categories_by_name[category_name] = category

    db.commit()

    for category in categories_by_name.values():
        db.refresh(category)

    return categories_by_name


def _seed_product_types(db: Session) -> dict[str, ProductType]:
    # Build a product-type lookup keyed by name so mapping rows can be created later.
    product_types_by_name: dict[str, ProductType] = {}

    for product_type_name in DEFAULT_PRODUCT_TYPES:
        product_type = (
            db.query(ProductType).filter(ProductType.name == product_type_name).first()
        )

        if product_type is None:
            product_type = ProductType(name=product_type_name)
            db.add(product_type)
            db.flush()
        elif product_type.is_deleted:
            product_type.is_deleted = False
            db.flush()

        product_types_by_name[product_type_name] = product_type

    db.commit()

    for product_type in product_types_by_name.values():
        db.refresh(product_type)

    return product_types_by_name


def _seed_category_product_types(
    db: Session,
    categories_by_name: dict[str, Category],
    product_types_by_name: dict[str, ProductType],
) -> None:
    for category_name, product_type_names in DEFAULT_CATEGORY_PRODUCT_TYPES.items():
        category = categories_by_name[category_name]

        for product_type_name in product_type_names:
            product_type = product_types_by_name[product_type_name]

            link = (
                db.query(CategoryProductType)
                .filter(
                    CategoryProductType.category_id == category.id,
                    CategoryProductType.product_type_id == product_type.id,
                )
                .first()
            )

            if link is None:
                db.add(
                    CategoryProductType(
                        category_id=category.id,
                        product_type_id=product_type.id,
                    )
                )

    db.commit()
