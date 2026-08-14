from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.category import (  # Import category request and response schemas.
    CategoryCreate,
    CategoryResponse,
)
from app.services.category_service import (
    create_category_service,  # Import the category-create service function.
    delete_category_service,  # Import the category-delete service function.
    get_categories_service,  # Import the category-list service function.
    get_category_by_id_service,  # Import the single-category lookup service function.
    restore_category_service,  # Import the category-restore service function.
    update_category_service,  # Import the category-update service function.
)

router = APIRouter(
    prefix="/categories", tags=["Categories"]
)  # Create the router for all category endpoints.


@router.get(
    "/", response_model=list[CategoryResponse]
)  # Expose an endpoint that returns all active categories.
def get_categories(
    db: Session = Depends(get_db),
):  # Define the route handler for listing categories.
    return get_categories_service(
        db
    )  # Delegate the list operation to the category service layer.


@router.get(
    "/{category_id}", response_model=CategoryResponse
)  # Expose an endpoint that returns one category by ID.
def get_category(
    category_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one category.
    category = get_category_by_id_service(
        db, category_id
    )  # Ask the service layer for the requested category.
    if category is None:  # Check whether the category was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )  # Return a 404 error when the category does not exist.
    return category  # Return the fetched category to the API client.


@router.post(
    "/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new category.
def create_category(
    category: CategoryCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a category.
    return create_category_service(
        db, category
    )  # Delegate category creation to the service layer.


@router.put(
    "/{category_id}", response_model=CategoryResponse
)  # Expose an endpoint that updates an existing category.
def update_category(
    category_id: int, category: CategoryCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a category.
    updated_category = update_category_service(
        db, category_id, category
    )  # Ask the service layer to update the requested category.
    if updated_category is None:  # Check whether the target category existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )  # Return a 404 error when the category does not exist.
    return updated_category  # Return the updated category to the API client.


@router.delete(
    "/{category_id}", response_model=CategoryResponse
)  # Expose an endpoint that soft deletes a category.
def delete_category(
    category_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a category.
    deleted_category = delete_category_service(
        db, category_id
    )  # Ask the service layer to soft delete the requested category.
    if deleted_category is None:  # Check whether the target category existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )  # Return a 404 error when the category does not exist.
    return deleted_category  # Return the soft-deleted category state to the API client.


@router.patch(
    "/{category_id}/restore", response_model=CategoryResponse
)  # Expose an endpoint that restores a soft-deleted category.
def restore_category(
    category_id: int, db: Session = Depends(get_db)
):  # Define the route handler for restoring a category.
    restored_category = restore_category_service(
        db, category_id
    )  # Ask the service layer to restore the requested category.
    if restored_category is None:  # Check whether the target category existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )  # Return a 404 error when the category does not exist.
    return restored_category  # Return the restored category to the API client.
