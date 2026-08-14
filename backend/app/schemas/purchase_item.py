from pydantic import BaseModel


class PurchaseItemBase(BaseModel):
    # Purchase reference
    purchase_id: int

    # Product bought
    product_id: int

    # Quantity purchased
    quantity: int

    # Cost price per unit
    cost_price: int


class PurchaseItemCreate(PurchaseItemBase):
    pass


class PurchaseItemResponse(PurchaseItemBase):
    id: int

    class Config:
        from_attributes = True
