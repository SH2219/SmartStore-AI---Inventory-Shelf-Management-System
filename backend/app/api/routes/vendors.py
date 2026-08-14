from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.vendor import (  # Import vendor request and response schemas.
    VendorCreate,
    VendorResponse,
)
from app.services.vendor_service import (
    create_vendor_service,  # Import the vendor-create service function.
    delete_vendor_service,  # Import the vendor-delete service function.
    get_vendor_by_id_service,  # Import the single-vendor lookup service function.
    get_vendors_service,  # Import the vendor-list service function.
    restore_vendor_service,  # Import the vendor-restore service function.
    update_vendor_service,  # Import the vendor-update service function.
)

router = APIRouter(
    prefix="/vendors", tags=["Vendors"]
)  # Create the router for all vendor endpoints.


@router.get(
    "/", response_model=list[VendorResponse]
)  # Expose an endpoint that returns all active vendors.
def get_vendors(
    db: Session = Depends(get_db),
):  # Define the route handler for listing vendors.
    return get_vendors_service(
        db
    )  # Delegate the list operation to the vendor service layer.


@router.get(
    "/{vendor_id}", response_model=VendorResponse
)  # Expose an endpoint that returns one vendor by ID.
def get_vendor(
    vendor_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one vendor.
    vendor = get_vendor_by_id_service(
        db, vendor_id
    )  # Ask the service layer for the requested vendor.
    if vendor is None:  # Check whether the vendor was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
        )  # Return a 404 error when the vendor does not exist.
    return vendor  # Return the fetched vendor to the API client.


@router.post(
    "/", response_model=VendorResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new vendor.
def create_vendor(
    vendor: VendorCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a vendor.
    return create_vendor_service(
        db, vendor
    )  # Delegate vendor creation to the service layer.


@router.put(
    "/{vendor_id}", response_model=VendorResponse
)  # Expose an endpoint that updates an existing vendor.
def update_vendor(
    vendor_id: int, vendor: VendorCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a vendor.
    updated_vendor = update_vendor_service(
        db, vendor_id, vendor
    )  # Ask the service layer to update the requested vendor.
    if updated_vendor is None:  # Check whether the target vendor existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
        )  # Return a 404 error when the vendor does not exist.
    return updated_vendor  # Return the updated vendor to the API client.


@router.delete(
    "/{vendor_id}", response_model=VendorResponse
)  # Expose an endpoint that soft deletes a vendor.
def delete_vendor(
    vendor_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a vendor.
    deleted_vendor = delete_vendor_service(
        db, vendor_id
    )  # Ask the service layer to soft delete the requested vendor.
    if deleted_vendor is None:  # Check whether the target vendor existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
        )  # Return a 404 error when the vendor does not exist.
    return deleted_vendor  # Return the soft-deleted vendor state to the API client.


@router.patch(
    "/{vendor_id}/restore", response_model=VendorResponse
)  # Expose an endpoint that restores a soft-deleted vendor.
def restore_vendor(
    vendor_id: int, db: Session = Depends(get_db)
):  # Define the route handler for restoring a vendor.
    restored_vendor = restore_vendor_service(
        db, vendor_id
    )  # Ask the service layer to restore the requested vendor.
    if restored_vendor is None:  # Check whether the target vendor existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
        )  # Return a 404 error when the vendor does not exist.
    return restored_vendor  # Return the restored vendor to the API client.
