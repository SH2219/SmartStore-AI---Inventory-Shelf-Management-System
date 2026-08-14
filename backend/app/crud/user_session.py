from datetime import datetime

from sqlalchemy.orm import Session

from app.models.user_session import UserSession


def create_user_session(
    db: Session, user_id: int, refresh_token_hash: str, expires_at: datetime
):
    db_session = UserSession(
        user_id=user_id,
        refresh_token_hash=refresh_token_hash,
        expires_at=expires_at,
    )  # Build one stored refresh-token session for the signed-in user.
    db.add(db_session)  # Register the new session with the current transaction.
    db.flush()  # Flush so the new session row gets an ID before the service commits.
    return db_session  # Return the uncommitted session row to the service layer.


def get_user_session_by_refresh_hash(db: Session, refresh_token_hash: str):
    return (
        db.query(UserSession)
        .filter(UserSession.refresh_token_hash == refresh_token_hash)
        .first()
    )  # Return the matching stored refresh-token session or None.


def revoke_user_session(db: Session, user_session: UserSession):
    user_session.is_revoked = (
        True  # Mark the stored session unusable for future refresh requests.
    )
    return user_session  # Return the mutated row so the service can commit once.
