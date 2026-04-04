# Import Session from SQLAlchemy ORM for database interactions
from sqlalchemy.orm import Session
# Import Product model from app.models.product
from app.models.product import Product
# Import ProductCreate schema from app.schemas.product
from app.schemas.product import ProductCreate

# Define function to create a new product in the database
def create_product(db: Session, product: ProductCreate):
    # Create a Product instance using the data from ProductCreate schema
    db_product = Product(**product.model_dump())
    # Add the new product to the database session
    db.add(db_product)
    # Commit the transaction to save changes
    db.commit()
    # Refresh the product instance to get updated data from DB
    db.refresh(db_product)
    # Return the created product
    return db_product

# Define function to retrieve all non-deleted products
def get_products(db: Session):
    # Query all products where is_deleted is False
    return db.query(Product).filter(Product.is_deleted == False).all()

# Define function to get a product by its ID if not deleted
def get_product_by_id(db: Session, product_id: int):
    # Query for product with matching ID and not deleted
    return db.query(Product).filter(
        Product.id == product_id,
        Product.is_deleted == False
    ).first()

# Define function to update an existing product
def update_product(db: Session, product_id: int, updated_data: ProductCreate):
    # Get the product by ID
    db_product = get_product_by_id(db, product_id)

    # If product not found, return None
    if not db_product:
        return None

    # Update the product's name
    db_product.name = updated_data.name
    # Update the product's barcode
    db_product.barcode = updated_data.barcode
    # Update the product's unit
    db_product.unit = updated_data.unit
    # Update the product's category_id
    db_product.category_id = updated_data.category_id

    # Commit the changes
    db.commit()
    # Refresh the product instance
    db.refresh(db_product)

    # Return the updated product
    return db_product

# Define function to soft delete a product
def delete_product(db: Session, product_id: int):
    # Get the product by ID
    db_product = get_product_by_id(db, product_id)

    # If product not found, return None
    if not db_product:
        return None

    # Set is_deleted to True for soft delete
    db_product.is_deleted = True  # Soft delete

    # Commit the changes
    db.commit()
    # Refresh the product instance
    db.refresh(db_product)

    # Return the deleted (soft) product
    return db_product