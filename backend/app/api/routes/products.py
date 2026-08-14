from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.product import (  # Import product request and response schemas.
    ProductCreate,
    ProductResponse,
    ProductSearchResponse,
)
from app.services.product_service import (
    create_product_service,  # Import the product-create service function.
    delete_product_service,  # Import the product-delete service function.
    get_product_by_id_service,  # Import the single-product lookup service function.
    get_products_service,  # Import the product-list service function.
    restore_product_service,  # Import the product-restore service function.
    search_products_service,  # Import the lexical product search service function.
    update_product_service,  # Import the product-update service function.
)

router = APIRouter(
    prefix="/products", tags=["Products"]
)  # Create the router for all product endpoints.


@router.get(
    "/", response_model=list[ProductResponse]
)  # Expose an endpoint that returns all active products.
def get_products(
    db: Session = Depends(get_db),
):  # Define the route handler for listing products.
    return get_products_service(
        db
    )  # Delegate the list operation to the product service layer.


@router.get(
    "/search", response_model=list[ProductSearchResponse]
)  # Expose an endpoint that returns keyword-matched products with stock totals.
def search_products(
    q: str, store_id: int | None = None, db: Session = Depends(get_db)
):  # Define the route handler for lexical product search.
    return search_products_service(
        db, q, store_id
    )  # Delegate the search and inventory aggregation to the product service layer.


@router.get(
    "/{product_id}", response_model=ProductResponse
)  # Expose an endpoint that returns one product by ID.
def get_product(
    product_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one product.
    product = get_product_by_id_service(
        db, product_id
    )  # Ask the service layer for the requested product.
    if product is None:  # Check whether the product was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )  # Return a 404 error when the product does not exist.
    return product  # Return the fetched product to the API client.


@router.post(
    "/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new product.
def create_product(
    product: ProductCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a product.
    return create_product_service(
        db, product
    )  # Delegate product creation to the service layer.


@router.put(
    "/{product_id}", response_model=ProductResponse
)  # Expose an endpoint that updates an existing product.
def update_product(
    product_id: int, product: ProductCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a product.
    updated_product = update_product_service(
        db, product_id, product
    )  # Ask the service layer to update the requested product.
    if updated_product is None:  # Check whether the target product existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )  # Return a 404 error when the product does not exist.
    return updated_product  # Return the updated product to the API client.


@router.delete(
    "/{product_id}", response_model=ProductResponse
)  # Expose an endpoint that soft deletes a product.
def delete_product(
    product_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a product.
    deleted_product = delete_product_service(
        db, product_id
    )  # Ask the service layer to soft delete the requested product.
    if deleted_product is None:  # Check whether the target product existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )  # Return a 404 error when the product does not exist.
    return deleted_product  # Return the soft-deleted product state to the API client.


@router.patch(
    "/{product_id}/restore", response_model=ProductResponse
)  # Expose an endpoint that restores a soft-deleted product.
def restore_product(
    product_id: int, db: Session = Depends(get_db)
):  # Define the route handler for restoring a product.
    restored_product = restore_product_service(
        db, product_id
    )  # Ask the service layer to restore the requested product.
    if restored_product is None:  # Check whether the target product existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )  # Return a 404 error when the product does not exist.
    return restored_product  # Return the restored product to the API client.
