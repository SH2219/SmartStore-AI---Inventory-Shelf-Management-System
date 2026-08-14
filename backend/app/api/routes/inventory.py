from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.inventory import (  # Import inventory request and response schemas.
    InventoryCreate,
    InventoryResponse,
)
from app.services.inventory_service import (
    create_inventory_service,  # Import the inventory-create service function.
    delete_inventory_service,  # Import the inventory-delete service function.
    get_inventory_by_id_service,  # Import the single-inventory lookup service function.
    get_inventory_by_status_service,  # Import the status-filtered inventory service function.
    get_inventory_by_store_service,  # Import the store-filtered inventory service function.
    get_inventory_service,  # Import the inventory-list service function.
    update_inventory_service,  # Import the inventory-update service function.
)

router = APIRouter(
    prefix="/inventory", tags=["Inventory"]
)  # Create the router for all inventory endpoints.


@router.get(
    "/", response_model=list[InventoryResponse]
)  # Expose an endpoint that returns all inventory rows.
def get_inventory(
    db: Session = Depends(get_db),
):  # Define the route handler for listing inventory rows.
    return get_inventory_service(
        db
    )  # Delegate the list operation to the inventory service layer.


@router.get(
    "/store/{store_id}", response_model=list[InventoryResponse]
)  # Expose an endpoint that returns inventory rows for one store.
def get_inventory_by_store(
    store_id: int, db: Session = Depends(get_db)
):  # Define the route handler for listing store-scoped inventory.
    return get_inventory_by_store_service(
        db, store_id
    )  # Delegate the store-filtered lookup to the inventory service layer.


@router.get(
    "/store/{store_id}/status/{status}", response_model=list[InventoryResponse]
)  # Expose an endpoint that returns inventory rows for one store filtered by status.
def get_inventory_by_status(
    store_id: int, status: str, db: Session = Depends(get_db)
):  # Define the route handler for listing status-filtered inventory.
    return get_inventory_by_status_service(
        db, store_id, status
    )  # Delegate the status-filtered lookup to the inventory service layer.


@router.get(
    "/{inventory_id}", response_model=InventoryResponse
)  # Expose an endpoint that returns one inventory row by ID.
def get_inventory_item(
    inventory_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one inventory row.
    inventory_item = get_inventory_by_id_service(
        db, inventory_id
    )  # Ask the service layer for the requested inventory row.
    if inventory_item is None:  # Check whether the inventory row was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found"
        )  # Return a 404 error when the inventory row does not exist.
    return inventory_item  # Return the fetched inventory row to the API client.


@router.post(
    "/", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new inventory row or increments an existing one.
def create_inventory(
    inventory: InventoryCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating inventory.
    return create_inventory_service(
        db, inventory
    )  # Delegate inventory creation to the service layer.


@router.put(
    "/{inventory_id}", response_model=InventoryResponse
)  # Expose an endpoint that updates an existing inventory row.
def update_inventory(
    inventory_id: int, inventory: InventoryCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating inventory.
    updated_inventory = update_inventory_service(
        db, inventory_id, inventory
    )  # Ask the service layer to update the requested inventory row.
    if updated_inventory is None:  # Check whether the target inventory row existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found"
        )  # Return a 404 error when the inventory row does not exist.
    return updated_inventory  # Return the updated inventory row to the API client.


@router.delete(
    "/{inventory_id}", response_model=InventoryResponse
)  # Expose an endpoint that deletes an inventory row.
def delete_inventory(
    inventory_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting inventory.
    deleted_inventory = delete_inventory_service(
        db, inventory_id
    )  # Ask the service layer to delete the requested inventory row.
    if deleted_inventory is None:  # Check whether the target inventory row existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found"
        )  # Return a 404 error when the inventory row does not exist.
    return deleted_inventory  # Return the deleted inventory row to the API client.
