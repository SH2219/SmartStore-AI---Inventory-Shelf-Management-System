from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.product_suggestion import (  # Import product-suggestion request and response schemas.
    ProductSuggestionCreate,
    ProductSuggestionResponse,
)
from app.services.product_suggestion_service import (
    create_product_suggestion_service,  # Import the product-suggestion-create service function.
    get_product_suggestion_by_id_service,  # Import the single-product-suggestion lookup service function.
    get_product_suggestions_service,  # Import the product-suggestion-list service function.
)

router = APIRouter(
    prefix="/product-suggestions", tags=["Product Suggestions"]
)  # Create the router for all product-suggestion endpoints.


@router.get(
    "/", response_model=list[ProductSuggestionResponse]
)  # Expose an endpoint that returns all product suggestions.
def get_product_suggestions(
    db: Session = Depends(get_db),
):  # Define the route handler for listing product suggestions.
    return get_product_suggestions_service(
        db
    )  # Delegate the list operation to the product-suggestion service layer.


@router.get(
    "/{suggestion_id}", response_model=ProductSuggestionResponse
)  # Expose an endpoint that returns one product suggestion by ID.
def get_product_suggestion(
    suggestion_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one product suggestion.
    suggestion = get_product_suggestion_by_id_service(
        db, suggestion_id
    )  # Ask the service layer for the requested product suggestion.
    if suggestion is None:  # Check whether the product suggestion was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product suggestion not found"
        )  # Return a 404 error when the product suggestion does not exist.
    return suggestion  # Return the fetched product suggestion to the API client.


@router.post(
    "/", response_model=ProductSuggestionResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new product suggestion.
def create_product_suggestion(
    suggestion: ProductSuggestionCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a product suggestion.
    return create_product_suggestion_service(
        db, suggestion
    )  # Delegate product-suggestion creation to the service layer.
