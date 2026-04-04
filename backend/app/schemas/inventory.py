from pydantic import BaseModel
from pydantic import model_validator
from typing import Literal
from typing import Optional

# -------------------------------
# Base schema
# -------------------------------
class InventoryBase(BaseModel):
    # Store where product exists
    store_id: int

    # Product being stored
    product_id: int

    # Shelf location
    compartment_id: Optional[int] = None

    # Quantity available
    quantity: int

    # Placement state of the stock
    status: Literal["allocated", "unallocated"] = "unallocated"

    @model_validator(mode="after")
    def validate_inventory_state(self):
        if self.status == "allocated" and self.compartment_id is None:
            raise ValueError("Allocated inventory must include compartment_id")

        if self.status == "unallocated":
            self.compartment_id = None

        return self


# -------------------------------
# Create schema
# -------------------------------
class InventoryCreate(InventoryBase):
    pass


# -------------------------------
# Response schema
# -------------------------------
class InventoryResponse(InventoryBase):
    # Unique inventory record ID
    id: int

    class Config:
        from_attributes = True
