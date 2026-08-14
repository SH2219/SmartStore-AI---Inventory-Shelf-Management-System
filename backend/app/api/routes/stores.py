from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.store import (  # Import store request and response schemas.
    StoreCreate,
    StoreResponse,
)
from app.services.store_service import (
    create_store_service,  # Import the store-create service function.
    delete_store_service,  # Import the store-delete service function.
    get_store_by_id_service,  # Import the single-store lookup service function.
    get_stores_service,  # Import the store-list service function.
    restore_store_service,  # Import the store-restore service function.
    update_store_service,  # Import the store-update service function.
)

router = APIRouter(
    prefix="/stores", tags=["Stores"]
)  # Create the router for all store endpoints.


@router.get(
    "/", response_model=list[StoreResponse]
)  # Expose an endpoint that returns all active stores.
def get_stores(
    db: Session = Depends(get_db),
):  # Define the route handler for listing stores.
    return get_stores_service(
        db
    )  # Delegate the list operation to the store service layer.


@router.get(
    "/{store_id}", response_model=StoreResponse
)  # Expose an endpoint that returns one store by ID.
def get_store(
    store_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one store.
    store = get_store_by_id_service(
        db, store_id
    )  # Ask the service layer for the requested store.
    if store is None:  # Check whether the store was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Store not found"
        )  # Return a 404 error when the store does not exist.
    return store  # Return the fetched store to the API client.


@router.post(
    "/", response_model=StoreResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new store.
def create_store(
    store: StoreCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a store.
    return create_store_service(
        db, store
    )  # Delegate store creation to the service layer.


@router.put(
    "/{store_id}", response_model=StoreResponse
)  # Expose an endpoint that updates an existing store.
def update_store(
    store_id: int, store: StoreCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a store.
    updated_store = update_store_service(
        db, store_id, store
    )  # Ask the service layer to update the requested store.
    if updated_store is None:  # Check whether the target store existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Store not found"
        )  # Return a 404 error when the store does not exist.
    return updated_store  # Return the updated store to the API client.


@router.delete(
    "/{store_id}", response_model=StoreResponse
)  # Expose an endpoint that soft deletes a store.
def delete_store(
    store_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a store.
    deleted_store = delete_store_service(
        db, store_id
    )  # Ask the service layer to soft delete the requested store.
    if deleted_store is None:  # Check whether the target store existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Store not found"
        )  # Return a 404 error when the store does not exist.
    return deleted_store  # Return the soft-deleted store state to the API client.


@router.patch(
    "/{store_id}/restore", response_model=StoreResponse
)  # Expose an endpoint that restores a soft-deleted store.
def restore_store(
    store_id: int, db: Session = Depends(get_db)
):  # Define the route handler for restoring a store.
    restored_store = restore_store_service(
        db, store_id
    )  # Ask the service layer to restore the requested store.
    if restored_store is None:  # Check whether the target store existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Store not found"
        )  # Return a 404 error when the store does not exist.
    return restored_store  # Return the restored store to the API client.
