from typing import Optional

from pydantic import BaseModel


# -------------------------------
# Base schema
# -------------------------------
class CompartmentBase(BaseModel):
    # Name of shelf/compartment
    name: str

    # Maximum capacity of shelf
    capacity: Optional[int] = None

    # Foreign key → Store
    store_id: int


# -------------------------------
# Create schema
# -------------------------------
class CompartmentCreate(CompartmentBase):
    pass


# -------------------------------
# Response schema
# -------------------------------
class CompartmentResponse(CompartmentBase):
    # DB ID
    id: int

    class Config:
        from_attributes = True
