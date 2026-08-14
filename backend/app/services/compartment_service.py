from sqlalchemy.orm import Session  # Import Session for database transaction typing.

from app.crud.compartment import (
    create_compartment,  # Import compartment creation CRUD function.
    delete_compartment,  # Import compartment deletion CRUD function.
    get_compartment_by_id,  # Import single-compartment fetch CRUD function.
    get_compartments,  # Import compartment list CRUD function.
    update_compartment,  # Import compartment update CRUD function.
)
from app.schemas.compartment import (
    CompartmentCreate,  # Import CompartmentCreate schema for input typing.
)
from app.services.transaction_service import commit_or_rollback


def get_compartments_service(
    db: Session,
):  # Define the service that returns all compartments.
    return get_compartments(
        db
    )  # Delegate the compartment list lookup to the CRUD layer.


def get_compartment_by_id_service(
    db: Session, compartment_id: int
):  # Define the service that fetches one compartment by ID.
    return get_compartment_by_id(
        db, compartment_id
    )  # Delegate the single-record lookup to the CRUD layer.


def create_compartment_service(
    db: Session, compartment: CompartmentCreate
):  # Define the service that creates a new compartment.
    created_compartment = create_compartment(
        db, compartment
    )  # Build the compartment inside the current transaction.
    commit_or_rollback(
        db, [created_compartment]
    )  # Commit the create operation as one transaction.
    return created_compartment  # Return the committed compartment.


def update_compartment_service(
    db: Session, compartment_id: int, compartment: CompartmentCreate
):  # Define the service that updates an existing compartment.
    updated_compartment = update_compartment(
        db, compartment_id, compartment
    )  # Apply the update inside the current transaction.
    if updated_compartment:
        commit_or_rollback(
            db, [updated_compartment]
        )  # Commit the update as one transaction.
    return updated_compartment  # Return the updated compartment or None if it was not found.


def delete_compartment_service(
    db: Session, compartment_id: int
):  # Define the service that deletes a compartment.
    deleted_compartment = delete_compartment(
        db, compartment_id
    )  # Mark the compartment for deletion inside the current transaction.
    if deleted_compartment:
        commit_or_rollback(db)  # Commit the delete as one transaction.
    return deleted_compartment  # Return the deleted compartment or None if it was not found.
