from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.category_suggestion import (  # Import category-suggestion request and response schemas.
    CategorySuggestionCreate,
    CategorySuggestionResponse,
)
from app.services.category_suggestion_service import (
    create_category_suggestion_service,  # Import the category-suggestion-create service function.
    get_category_suggestion_by_id_service,  # Import the single-category-suggestion lookup service function.
    get_category_suggestions_service,  # Import the category-suggestion-list service function.
)

router = APIRouter(
    prefix="/category-suggestions", tags=["Category Suggestions"]
)  # Create the router for all category-suggestion endpoints.


@router.get(
    "/", response_model=list[CategorySuggestionResponse]
)  # Expose an endpoint that returns all category suggestions.
def get_category_suggestions(
    db: Session = Depends(get_db),
):  # Define the route handler for listing category suggestions.
    return get_category_suggestions_service(
        db
    )  # Delegate the list operation to the category-suggestion service layer.


@router.get(
    "/{suggestion_id}", response_model=CategorySuggestionResponse
)  # Expose an endpoint that returns one category suggestion by ID.
def get_category_suggestion(
    suggestion_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one category suggestion.
    suggestion = get_category_suggestion_by_id_service(
        db, suggestion_id
    )  # Ask the service layer for the requested category suggestion.
    if suggestion is None:  # Check whether the category suggestion was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category suggestion not found",
        )  # Return a 404 error when the category suggestion does not exist.
    return suggestion  # Return the fetched category suggestion to the API client.


@router.post(
    "/", response_model=CategorySuggestionResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new category suggestion.
def create_category_suggestion(
    suggestion: CategorySuggestionCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a category suggestion.
    return create_category_suggestion_service(
        db, suggestion
    )  # Delegate category-suggestion creation to the service layer.
