from pydantic import BaseModel

# -------------------------------
# Base schema (shared fields)
# -------------------------------

class CategoryBase(BaseModel):
    
    # Name of the category (e.g., Grocery, Medical)
    name:str
    
# -------------------------------
# Schema used when creating category
# -------------------------------

class CategoryCreate(CategoryBase):
    # Inherits all fields from CategoryBase
    # No extra fields needed for now
    pass

# Inherits all fields from CategoryBase
    # No extra fields needed for now
    
class CategoryResponse(CategoryBase):
    # ID comes from database (auto-generated)
    id: int
    
    class Config:
        # Allows SQLAlchemy model → Pydantic conversion
        from_attributes = True