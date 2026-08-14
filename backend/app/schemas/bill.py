from datetime import datetime

from pydantic import BaseModel


# -------------------------------
# Base schema
# -------------------------------
class BillBase(BaseModel):
    # Store where bill is generated
    store_id: int


# -------------------------------
# Create schema
# -------------------------------
class BillCreate(BillBase):
    pass


# -------------------------------
# Response schema
# -------------------------------
class BillResponse(BillBase):
    # Bill ID
    id: int

    # Timestamp of bill
    created_at: datetime

    class Config:
        from_attributes = True
