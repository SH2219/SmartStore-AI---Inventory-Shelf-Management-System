from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.bill_item import (  # Import bill-item request and response schemas.
    BillItemCreate,
    BillItemResponse,
)
from app.services.bill_item_service import (
    create_bill_item_service,  # Import the bill-item-create service function.
    get_bill_item_by_id_service,  # Import the single-bill-item lookup service function.
    get_bill_items_service,  # Import the bill-item-list service function.
)

router = APIRouter(
    prefix="/bill-items", tags=["Bill Items"]
)  # Create the router for all bill-item endpoints.


@router.get(
    "/bill/{bill_id}", response_model=list[BillItemResponse]
)  # Expose an endpoint that returns all items for one bill.
def get_bill_items(
    bill_id: int, db: Session = Depends(get_db)
):  # Define the route handler for listing bill items by bill.
    return get_bill_items_service(
        db, bill_id
    )  # Delegate the bill-item lookup to the service layer.


@router.get(
    "/{bill_item_id}", response_model=BillItemResponse
)  # Expose an endpoint that returns one bill item by ID.
def get_bill_item(
    bill_item_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one bill item.
    bill_item = get_bill_item_by_id_service(
        db, bill_item_id
    )  # Ask the service layer for the requested bill item.
    if bill_item is None:  # Check whether the bill item was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Bill item not found"
        )  # Return a 404 error when the bill item does not exist.
    return bill_item  # Return the fetched bill item to the API client.


@router.post(
    "/", response_model=BillItemResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new bill item.
def create_bill_item(
    item: BillItemCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a bill item.
    return create_bill_item_service(
        db, item
    )  # Delegate bill-item creation to the service layer.
