from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.product_type import (  # Import product-type request and response schemas.
    ProductTypeCreate,
    ProductTypeResponse,
)
from app.services.product_type_service import (
    create_product_type_service,  # Import the product-type-create service function.
    delete_product_type_service,  # Import the product-type-delete service function.
    get_product_type_by_id_service,  # Import the single-product-type lookup service function.
    get_product_types_by_category_service,  # Import the category-filtered product-type service function.
    get_product_types_service,  # Import the product-type-list service function.
    restore_product_type_service,  # Import the product-type-restore service function.
    update_product_type_service,  # Import the product-type-update service function.
)

router = APIRouter(
    prefix="/product-types", tags=["Product Types"]
)  # Create the router for all product-type endpoints.


@router.get(
    "/", response_model=list[ProductTypeResponse]
)  # Expose an endpoint that returns all active product types.
def get_product_types(
    db: Session = Depends(get_db),
):  # Define the route handler for listing product types.
    return get_product_types_service(
        db
    )  # Delegate the list operation to the product-type service layer.


@router.get(
    "/category/{category_id}", response_model=list[ProductTypeResponse]
)  # Expose an endpoint that returns product types mapped to one category.
def get_product_types_by_category(
    category_id: int, db: Session = Depends(get_db)
):  # Define the route handler for listing product types by category.
    return get_product_types_by_category_service(
        db, category_id
    )  # Delegate the category-filtered list operation to the product-type service layer.


@router.get(
    "/{product_type_id}", response_model=ProductTypeResponse
)  # Expose an endpoint that returns one product type by ID.
def get_product_type(
    product_type_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one product type.
    product_type = get_product_type_by_id_service(
        db, product_type_id
    )  # Ask the service layer for the requested product type.
    if product_type is None:  # Check whether the product type was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product type not found"
        )  # Return a 404 error when the product type does not exist.
    return product_type  # Return the fetched product type to the API client.


@router.post(
    "/", response_model=ProductTypeResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new product type.
def create_product_type(
    product_type: ProductTypeCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a product type.
    return create_product_type_service(
        db, product_type
    )  # Delegate product-type creation to the service layer.


@router.put(
    "/{product_type_id}", response_model=ProductTypeResponse
)  # Expose an endpoint that updates an existing product type.
def update_product_type(
    product_type_id: int, product_type: ProductTypeCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a product type.
    updated_product_type = update_product_type_service(
        db, product_type_id, product_type
    )  # Ask the service layer to update the requested product type.
    if updated_product_type is None:  # Check whether the target product type existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product type not found"
        )  # Return a 404 error when the product type does not exist.
    return updated_product_type  # Return the updated product type to the API client.


@router.delete(
    "/{product_type_id}", response_model=ProductTypeResponse
)  # Expose an endpoint that soft deletes a product type.
def delete_product_type(
    product_type_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a product type.
    deleted_product_type = delete_product_type_service(
        db, product_type_id
    )  # Ask the service layer to soft delete the requested product type.
    if deleted_product_type is None:  # Check whether the target product type existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product type not found"
        )  # Return a 404 error when the product type does not exist.
    return deleted_product_type  # Return the soft-deleted product type state to the API client.


@router.patch(
    "/{product_type_id}/restore", response_model=ProductTypeResponse
)  # Expose an endpoint that restores a soft-deleted product type.
def restore_product_type(
    product_type_id: int, db: Session = Depends(get_db)
):  # Define the route handler for restoring a product type.
    restored_product_type = restore_product_type_service(
        db, product_type_id
    )  # Ask the service layer to restore the requested product type.
    if restored_product_type is None:  # Check whether the target product type existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product type not found"
        )  # Return a 404 error when the product type does not exist.
    return restored_product_type  # Return the restored product type to the API client.
