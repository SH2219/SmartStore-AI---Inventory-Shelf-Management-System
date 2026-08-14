from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.bill import (
    BillCreate,
    BillResponse,
)  # Import bill request and response schemas.
from app.services.bill_service import (
    create_bill_service,  # Import the bill-create service function.
    get_bill_by_id_service,  # Import the single-bill lookup service function.
    get_bills_by_store_service,  # Import the store-filtered bill service function.
    get_bills_service,  # Import the bill-list service function.
)

router = APIRouter(
    prefix="/bills", tags=["Bills"]
)  # Create the router for all bill endpoints.


@router.get(
    "/", response_model=list[BillResponse]
)  # Expose an endpoint that returns all bills.
def get_bills(
    db: Session = Depends(get_db),
):  # Define the route handler for listing bills.
    return get_bills_service(
        db
    )  # Delegate the list operation to the bill service layer.


@router.get(
    "/store/{store_id}", response_model=list[BillResponse]
)  # Expose an endpoint that returns all bills for one store.
def get_bills_by_store(
    store_id: int, db: Session = Depends(get_db)
):  # Define the route handler for listing store-scoped bills.
    return get_bills_by_store_service(
        db, store_id
    )  # Delegate the store-filtered lookup to the bill service layer.


@router.get(
    "/{bill_id}", response_model=BillResponse
)  # Expose an endpoint that returns one bill by ID.
def get_bill(
    bill_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one bill.
    bill = get_bill_by_id_service(
        db, bill_id
    )  # Ask the service layer for the requested bill.
    if bill is None:  # Check whether the bill was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Bill not found"
        )  # Return a 404 error when the bill does not exist.
    return bill  # Return the fetched bill to the API client.


@router.post(
    "/", response_model=BillResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new bill.
def create_bill(
    bill: BillCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a bill.
    return create_bill_service(db, bill)  # Delegate bill creation to the service layer.
