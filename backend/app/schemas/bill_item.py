from pydantic import BaseModel


# -------------------------------
# Base schema
# -------------------------------
class BillItemBase(BaseModel):
    # Which bill it belongs to
    bill_id: int

    # Product sold
    product_id: int

    # Quantity sold
    quantity: int

    # Price per item
    price: int


# -------------------------------
# Create schema
# -------------------------------
class BillItemCreate(BillItemBase):
    pass


# -------------------------------
# Response schema
# -------------------------------
class BillItemResponse(BillItemBase):
    id: int

    class Config:
        from_attributes = True
