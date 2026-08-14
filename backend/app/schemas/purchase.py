from datetime import datetime

from pydantic import BaseModel


class PurchaseBase(BaseModel):
    # Store receiving stock
    store_id: int

    # Vendor supplying stock
    vendor_id: int


class PurchaseCreate(PurchaseBase):
    pass


class PurchaseResponse(PurchaseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
