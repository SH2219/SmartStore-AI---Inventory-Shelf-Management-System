from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.purchase_item import (  # Import purchase-item request and response schemas.
    PurchaseItemCreate,
    PurchaseItemResponse,
)
from app.services.purchase_item_service import (
    create_purchase_item_service,  # Import the purchase-item-create service function.
    get_purchase_item_by_id_service,  # Import the single-purchase-item lookup service function.
    get_purchase_items_service,  # Import the purchase-item-list service function.
)

router = APIRouter(
    prefix="/purchase-items", tags=["Purchase Items"]
)  # Create the router for all purchase-item endpoints.


@router.get(
    "/purchase/{purchase_id}", response_model=list[PurchaseItemResponse]
)  # Expose an endpoint that returns all items for one purchase.
def get_purchase_items(
    purchase_id: int, db: Session = Depends(get_db)
):  # Define the route handler for listing purchase items by purchase.
    return get_purchase_items_service(
        db, purchase_id
    )  # Delegate the purchase-item lookup to the service layer.


@router.get(
    "/{purchase_item_id}", response_model=PurchaseItemResponse
)  # Expose an endpoint that returns one purchase item by ID.
def get_purchase_item(
    purchase_item_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one purchase item.
    purchase_item = get_purchase_item_by_id_service(
        db, purchase_item_id
    )  # Ask the service layer for the requested purchase item.
    if purchase_item is None:  # Check whether the purchase item was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Purchase item not found"
        )  # Return a 404 error when the purchase item does not exist.
    return purchase_item  # Return the fetched purchase item to the API client.


@router.post(
    "/", response_model=PurchaseItemResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new purchase item.
def create_purchase_item(
    item: PurchaseItemCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a purchase item.
    return create_purchase_item_service(
        db, item
    )  # Delegate purchase-item creation to the service layer.
