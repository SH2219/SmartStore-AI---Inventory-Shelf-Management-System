from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_email(
    db: Session, email: str
):  # Fetch one user by unique email for login and registration checks.
    return (
        db.query(User).filter(User.email == email).first()
    )  # Return None when no matching user exists.


def get_user_by_id(
    db: Session, user_id: int
):  # Fetch one user by primary key for token-based lookups.
    return (
        db.query(User).filter(User.id == user_id).first()
    )  # Return None when the token points to a missing user.


def create_user(
    db: Session, email: str, full_name: str, password_hash: str, role: str
):  # Build a new user row inside the current transaction.
    db_user = User(
        email=email,
        full_name=full_name,
        password_hash=password_hash,
        role=role,
    )  # Create the ORM entity from validated registration data.
    db.add(db_user)  # Register the new user with the current session.
    db.flush()  # Flush so the auth service can issue a token with the generated user ID.
    return db_user  # Return the uncommitted ORM object to the service layer.


def update_user(db: Session, user: User):
    db.flush()  # Flush user changes such as active-state updates before one service-level commit.
    return user  # Return the same ORM row so the service can continue using it.
