from fastapi import (  # Import FastAPI helpers for router creation, DI, and HTTP errors.
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session  # Import Session for database dependency typing.

from app.api.dependencies import get_db  # Import the database session dependency.
from app.schemas.compartment import (  # Import compartment request and response schemas.
    CompartmentCreate,
    CompartmentResponse,
)
from app.services.compartment_service import (
    create_compartment_service,  # Import the compartment-create service function.
    delete_compartment_service,  # Import the compartment-delete service function.
    get_compartment_by_id_service,  # Import the single-compartment lookup service function.
    get_compartments_service,  # Import the compartment-list service function.
    update_compartment_service,  # Import the compartment-update service function.
)

router = APIRouter(
    prefix="/compartments", tags=["Compartments"]
)  # Create the router for all compartment endpoints.


@router.get(
    "/", response_model=list[CompartmentResponse]
)  # Expose an endpoint that returns all compartments.
def get_compartments(
    db: Session = Depends(get_db),
):  # Define the route handler for listing compartments.
    return get_compartments_service(
        db
    )  # Delegate the list operation to the compartment service layer.


@router.get(
    "/{compartment_id}", response_model=CompartmentResponse
)  # Expose an endpoint that returns one compartment by ID.
def get_compartment(
    compartment_id: int, db: Session = Depends(get_db)
):  # Define the route handler for fetching one compartment.
    compartment = get_compartment_by_id_service(
        db, compartment_id
    )  # Ask the service layer for the requested compartment.
    if compartment is None:  # Check whether the compartment was found.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Compartment not found"
        )  # Return a 404 error when the compartment does not exist.
    return compartment  # Return the fetched compartment to the API client.


@router.post(
    "/", response_model=CompartmentResponse, status_code=status.HTTP_201_CREATED
)  # Expose an endpoint that creates a new compartment.
def create_compartment(
    compartment: CompartmentCreate, db: Session = Depends(get_db)
):  # Define the route handler for creating a compartment.
    return create_compartment_service(
        db, compartment
    )  # Delegate compartment creation to the service layer.


@router.put(
    "/{compartment_id}", response_model=CompartmentResponse
)  # Expose an endpoint that updates an existing compartment.
def update_compartment(
    compartment_id: int, compartment: CompartmentCreate, db: Session = Depends(get_db)
):  # Define the route handler for updating a compartment.
    updated_compartment = update_compartment_service(
        db, compartment_id, compartment
    )  # Ask the service layer to update the requested compartment.
    if updated_compartment is None:  # Check whether the target compartment existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Compartment not found"
        )  # Return a 404 error when the compartment does not exist.
    return updated_compartment  # Return the updated compartment to the API client.


@router.delete(
    "/{compartment_id}", response_model=CompartmentResponse
)  # Expose an endpoint that hard deletes a compartment.
def delete_compartment(
    compartment_id: int, db: Session = Depends(get_db)
):  # Define the route handler for deleting a compartment.
    deleted_compartment = delete_compartment_service(
        db, compartment_id
    )  # Ask the service layer to delete the requested compartment.
    if deleted_compartment is None:  # Check whether the target compartment existed.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Compartment not found"
        )  # Return a 404 error when the compartment does not exist.
    return (
        deleted_compartment  # Return the deleted compartment state to the API client.
    )
