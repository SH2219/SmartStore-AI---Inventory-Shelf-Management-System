from pydantic import BaseModel


class ProductBase(BaseModel):
    # Name of actual sellable product (brand / variant / pack)
    name: str

    # Unique barcode for scanning
    barcode: str

    # Unit of measurement (kg, liter, piece)
    unit: str

    # Foreign key -> ProductType table
    product_type_id: int


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    # Database-generated ID
    id: int

    class Config:
        from_attributes = True


class ProductSearchResponse(ProductResponse):
    # Human-readable generic product-type label.
    product_type_name: str

    # Total stock matched for this product.
    total_inventory: int

    # Stock already allocated to compartments.
    allocated_inventory: int

    # Stock still waiting for placement.
    unallocated_inventory: int
