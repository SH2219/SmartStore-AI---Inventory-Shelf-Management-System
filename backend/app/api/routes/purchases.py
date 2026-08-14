from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.purchase import (  # Import purchase request and response schemas.
    PurchaseCreate,
    PurchaseResponse,
)
from app.services.purchase_service import (
    create_purchase_service,  # Import the purchase-create service function.
    get_purchase_by_id_service,  # Import the single-purchase lookup service function.
    get_purchases_service,  # Import the purchase-list service function.
)

router = APIRouter(
    prefix="/purchases", tags=["Purchases"]
)  # Create the router for all purchase endpoints.


@router.get(
    "/", response_model=list[PurchaseResponse]
)  # Expose an endpoint that returns all purchases.
def get_purchases(
    db: Session = Depends(get_db),
):  # Define the route handler for listing purchases.
    return get_purchases_service(
        db
    )  # Delegate the list operation to the purchase service layer.


@router.get(
    "/{purchase_id}", response_model=PurchaseResponse
)  # Expose an endpoint that returns one purchase by ID.
def get_purchase(
    purchase_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one purchase.
    purchase = get_purchase_by_id_service(
        db, purchase_id
    )  # Ask the service layer for the requested purchase.
    if purchase is None:  # Check whether the purchase was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Purchase not found"
        )  # Return a 404 error when the purchase does not exist.
    return purchase  # Return the fetched purchase to the API client.


@router.post(
    "/", response_model=PurchaseResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new purchase.
def create_purchase(
    purchase: PurchaseCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a purchase.
    return create_purchase_service(
        db, purchase
    )  # Delegate purchase creation to the service layer.
