from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.crud.user import create_user, get_user_by_email
from app.crud.user_session import (
    create_user_session,
    get_user_session_by_refresh_hash,
    revoke_user_session,
)
from app.schemas.auth import (
    LogoutRequest,
    RefreshTokenRequest,
    TokenPairResponse,
    UserLogin,
    UserRegister,
)
from app.services.transaction_service import commit_or_rollback

ALLOWED_ROLES = {"admin", "manager", "staff"}


def register_user_service(db: Session, user: UserRegister):
    normalized_email = (
        user.email.lower()
    )  # Normalize email so login and duplicate checks are consistent.

    if user.role not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role",
        )  # Reject unknown roles early so the frontend gets predictable validation feedback.

    if get_user_by_email(db, normalized_email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        )  # Prevent duplicate accounts for the same email identity.

    password_hash = hash_password(
        user.password
    )  # Convert the raw password into a stored hash before saving anything.
    db_user = create_user(
        db,
        email=normalized_email,
        full_name=user.full_name,
        password_hash=password_hash,
        role=user.role,
    )  # Build the new user row inside the current transaction.
    commit_or_rollback(db, [db_user])  # Commit once so registration is all-or-nothing.
    return db_user  # Return the newly created user for frontend confirmation.


def _build_token_pair(db: Session, user) -> TokenPairResponse:
    refresh_token = (
        create_refresh_token()
    )  # Generate a new opaque refresh token for this session.
    refresh_token_hash = hash_refresh_token(
        refresh_token
    )  # Hash it before storing anything in the database.
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )  # Set refresh-token lifetime from config.
    db_session = create_user_session(
        db,
        user_id=user.id,
        refresh_token_hash=refresh_token_hash,
        expires_at=expires_at,
    )  # Create one persisted session row for refresh-token rotation and logout.
    access_token = create_access_token(
        user.id, user.role
    )  # Issue the short-lived access token used on normal API requests.
    commit_or_rollback(
        db, [db_session]
    )  # Commit the session creation so both tokens are backed by stored session state.
    return TokenPairResponse(
        access_token=access_token, refresh_token=refresh_token
    )  # Return both tokens to the frontend.


def login_user_service(db: Session, credentials: UserLogin) -> TokenPairResponse:
    normalized_email = (
        credentials.email.lower()
    )  # Normalize email so login lookup matches registration storage.
    user = get_user_by_email(
        db, normalized_email
    )  # Look up the account by email address.

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )  # Do not reveal whether the email or password was wrong.

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )  # Block disabled accounts from authenticating.

    return _build_token_pair(
        db, user
    )  # Issue an access token plus a stored refresh-token session.


def refresh_access_token_service(
    db: Session, payload: RefreshTokenRequest
) -> TokenPairResponse:
    refresh_token_hash = hash_refresh_token(
        payload.refresh_token
    )  # Hash the presented refresh token for a DB lookup.
    user_session = get_user_session_by_refresh_hash(
        db, refresh_token_hash
    )  # Read the stored session row for this refresh token.

    if user_session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )  # Reject unknown refresh tokens safely.

    if user_session.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked",
        )  # Reject refresh tokens that were already logged out or rotated away.

    if datetime.now(timezone.utc) >= user_session.expires_at.replace(
        tzinfo=timezone.utc
    ):
        revoke_user_session(
            db, user_session
        )  # Mark the expired refresh-token session unusable immediately.
        commit_or_rollback(
            db, [user_session]
        )  # Persist expiry revocation before returning the error.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
        )  # Force the client to log in again after refresh-token expiry.

    if not user_session.user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )  # Block disabled users from refreshing sessions too.

    revoke_user_session(
        db, user_session
    )  # Rotate refresh tokens by revoking the old session row first.
    db.flush()  # Flush the revocation so the old token cannot be reused inside the same transaction.
    return _build_token_pair(
        db, user_session.user
    )  # Create and return a fresh access/refresh pair.


def logout_user_service(db: Session, payload: LogoutRequest) -> None:
    refresh_token_hash = hash_refresh_token(
        payload.refresh_token
    )  # Hash the presented refresh token for a DB lookup.
    user_session = get_user_session_by_refresh_hash(
        db, refresh_token_hash
    )  # Read the stored session row if it exists.

    if user_session is None:
        return  # Treat unknown refresh tokens as already logged out for an idempotent client experience.

    revoke_user_session(
        db, user_session
    )  # Mark the stored refresh-token session unusable.
    commit_or_rollback(
        db, [user_session]
    )  # Persist logout once so the refresh token cannot be reused.
