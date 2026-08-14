from pydantic import BaseModel


class CategoryBase(BaseModel):
    # Name of the category (e.g., Grocery, Medical)
    name: str


class CategoryCreate(CategoryBase):
    # Inherits all fields from CategoryBase.
    pass


class CategoryResponse(CategoryBase):
    # ID comes from database (auto-generated).
    id: int

    class Config:
        # Allows SQLAlchemy model -> Pydantic conversion.
        from_attributes = True
