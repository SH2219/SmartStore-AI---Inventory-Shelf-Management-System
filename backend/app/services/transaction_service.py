from collections.abc import (
    Iterable,  # Import Iterable so callers can pass multiple ORM objects to refresh.
)

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session  # Import Session for commit/rollback operations.


def commit_or_rollback(
    db: Session, refresh_objects: Iterable[object] = ()
) -> None:  # Commit once and rollback automatically on failure.
    try:  # Attempt to finish the current transaction.
        db.commit()  # Persist every staged change as one atomic database commit.
    except SQLAlchemyError:  # Roll back on database/ORM commit errors.
        db.rollback()  # Undo the whole transaction so callers do not see partial writes.
        raise  # Re-raise the original exception so the request still fails visibly.

    for (
        obj
    ) in refresh_objects:  # Refresh any ORM instances the caller still wants to return.
        if (
            obj is not None
        ):  # Skip missing objects so callers can pass optional rows safely.
            db.refresh(
                obj
            )  # Pull the committed database state back onto the ORM instance.
