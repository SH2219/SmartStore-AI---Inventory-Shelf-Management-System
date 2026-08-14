from pydantic import BaseModel


class ProductTypeCreate(BaseModel):
    # Name of generic product type (Milk, Juice, Notebook, etc.)
    name: str


class ProductTypeResponse(BaseModel):
    # Database-generated ID
    id: int

    # Name of generic product type
    name: str

    class Config:
        from_attributes = True
