from typing import Optional  # Import Optional so contact can be nullable.

from pydantic import (
    BaseModel,
)  # Import BaseModel so vendor schemas can use Pydantic validation.


class VendorBase(BaseModel):  # Define the shared base schema for vendor data.
    name: str  # Store the vendor name.
    contact: Optional[str] = None  # Store optional vendor contact details.


class VendorCreate(VendorBase):  # Define the schema used when creating a vendor.
    pass  # Reuse the base vendor fields without adding anything new.


class VendorResponse(VendorBase):  # Define the schema used when returning vendor data.
    id: int  # Expose the database-generated vendor ID.

    class Config:  # Define schema configuration for ORM compatibility.
        from_attributes = (
            True  # Allow SQLAlchemy model instances to be returned directly.
        )
