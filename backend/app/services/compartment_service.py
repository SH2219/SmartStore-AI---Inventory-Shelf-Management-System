from sqlalchemy.orm import Session  # Import Session for database transaction typing.
from app.crud.compartment import create_compartment  # Import compartment creation CRUD function.
from app.crud.compartment import delete_compartment  # Import compartment deletion CRUD function.
from app.crud.compartment import get_compartment_by_id  # Import single-compartment fetch CRUD function.
from app.crud.compartment import get_compartments  # Import compartment list CRUD function.
from app.crud.compartment import update_compartment  # Import compartment update CRUD function.
from app.schemas.compartment import CompartmentCreate  # Import CompartmentCreate schema for input typing.


def get_compartments_service(db: Session):  # Define the service that returns all compartments.
    return get_compartments(db)  # Delegate the compartment list lookup to the CRUD layer.


def get_compartment_by_id_service(db: Session, compartment_id: int):  # Define the service that fetches one compartment by ID.
    return get_compartment_by_id(db, compartment_id)  # Delegate the single-record lookup to the CRUD layer.


def create_compartment_service(db: Session, compartment: CompartmentCreate):  # Define the service that creates a new compartment.
    return create_compartment(db, compartment)  # Delegate the create operation to the CRUD layer.


def update_compartment_service(db: Session, compartment_id: int, compartment: CompartmentCreate):  # Define the service that updates an existing compartment.
    return update_compartment(db, compartment_id, compartment)  # Delegate the update operation to the CRUD layer.


def delete_compartment_service(db: Session, compartment_id: int):  # Define the service that deletes a compartment.
    return delete_compartment(db, compartment_id)  # Delegate the delete operation to the CRUD layer.
