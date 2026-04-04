from pydantic import BaseModel

# -------------------------------
# Base schema for Product
# -------------------------------
class ProductBase(BaseModel):
    # Name of product (Milk, Laptop, etc.)
    name: str

    # Unique barcode for scanning
    barcode: str

    # Unit of measurement (kg, liter, piece)
    unit: str

    # Foreign key → Category table
    category_id: int


# -------------------------------
# Used for creating product
# -------------------------------
class ProductCreate(ProductBase):
    # Inherits everything
    pass


# -------------------------------
# Response schema
# -------------------------------
class ProductResponse(ProductBase):
    # Database-generated ID
    id: int

    class Config:
        from_attributes = True