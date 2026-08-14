from pydantic import BaseModel


class CategorySuggestionCreate(BaseModel):
    name: str
    suggested_by: str | None = None


class CategorySuggestionResponse(BaseModel):
    id: int
    name: str
    suggested_by: str | None = None

    class Config:
        from_attributes = True
