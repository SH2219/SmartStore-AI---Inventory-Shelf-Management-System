from pydantic import BaseModel


class ProductSuggestionCreate(BaseModel):
    name: str
    barcode: str | None = None
    suggested_by: str | None = None


class ProductSuggestionResponse(BaseModel):
    id: int
    name: str
    barcode: str | None = None
    suggested_by: str | None = None

    class Config:
        from_attributes = True
