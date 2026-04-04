from pydantic import BaseModel
from typing import Optional

# -------------------------------
# Base schema
# -------------------------------
class StoreBase(BaseModel):
    # Store name
    name: str

    # Optional location (can be None)
    location: Optional[str] = None


# -------------------------------
# Create schema
# -------------------------------
class StoreCreate(StoreBase):
    pass


# -------------------------------
# Response schema
# -------------------------------
class StoreResponse(StoreBase):
    # Store ID
    id: int

    class Config:
        from_attributes = True