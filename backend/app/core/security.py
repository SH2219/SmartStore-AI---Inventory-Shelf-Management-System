import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone

from app.core.config import settings


def hash_password(password: str) -> str:
    salt = secrets.token_hex(
        16
    )  # Generate a unique salt so equal passwords do not share the same stored hash.
    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )  # Derive a strong password hash using a standard KDF from the Python standard library.
    return f"{salt}${derived_key.hex()}"  # Store salt and hash together so the password can be verified later.


def verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, stored_hash = password_hash.split(
            "$", 1
        )  # Recover the original salt and stored derived key.
    except ValueError:
        return False  # Reject malformed stored password hashes safely.

    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )  # Recompute the same derived key for the provided password attempt.
    return hmac.compare_digest(
        derived_key.hex(), stored_hash
    )  # Use constant-time comparison to avoid timing leaks.


def _b64url_encode(raw: bytes) -> str:
    return (
        base64.urlsafe_b64encode(raw).rstrip(b"=").decode("utf-8")
    )  # Encode JWT parts without padding.


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (
        -len(value) % 4
    )  # Restore base64 padding removed during URL-safe encoding.
    return base64.urlsafe_b64decode(
        f"{value}{padding}".encode("utf-8")
    )  # Decode one JWT part back into bytes.


def create_access_token(user_id: int, role: str) -> str:
    header = {
        "alg": "HS256",
        "typ": "JWT",
    }  # Describe the token as an HMAC-signed JWT-style bearer token.
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )  # Set token expiry from config.
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": int(expires_at.timestamp()),
        "type": "access",
    }  # Keep the token payload small and frontend-friendly.

    encoded_header = _b64url_encode(
        json.dumps(header, separators=(",", ":")).encode("utf-8")
    )  # Serialize and encode the header.
    encoded_payload = _b64url_encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )  # Serialize and encode the claims.
    signing_input = f"{encoded_header}.{encoded_payload}".encode(
        "utf-8"
    )  # Build the signed token prefix.
    signature = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()  # Sign the token using the configured secret key.
    encoded_signature = _b64url_encode(
        signature
    )  # Encode the signature into bearer-token form.
    return f"{encoded_header}.{encoded_payload}.{encoded_signature}"  # Return the complete access token string.


def decode_access_token(token: str) -> dict | None:
    try:
        encoded_header, encoded_payload, encoded_signature = token.split(
            "."
        )  # Split the bearer token into JWT-style parts.
    except ValueError:
        return None  # Reject malformed tokens safely.

    signing_input = f"{encoded_header}.{encoded_payload}".encode(
        "utf-8"
    )  # Rebuild the exact signed message.
    expected_signature = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()  # Recompute the signature using the configured secret key.

    if not hmac.compare_digest(_b64url_encode(expected_signature), encoded_signature):
        return None  # Reject tokens whose signature does not match.

    try:
        payload = json.loads(
            _b64url_decode(encoded_payload).decode("utf-8")
        )  # Decode the token claims into a Python dictionary.
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return None  # Reject malformed token payloads safely.

    expires_at = payload.get("exp")  # Read the expiry timestamp from the claims.
    if not isinstance(expires_at, int):
        return None  # Reject tokens without a valid expiry.

    if datetime.now(timezone.utc).timestamp() >= expires_at:
        return None  # Reject expired tokens.

    if payload.get("type") != "access":
        return None  # Reject tokens that were not issued for normal API access.

    return payload  # Return verified claims to the auth dependency layer.


def create_refresh_token() -> str:
    return secrets.token_urlsafe(
        48
    )  # Generate a long random opaque refresh token for session rotation.


def hash_refresh_token(refresh_token: str) -> str:
    return hashlib.sha256(
        refresh_token.encode("utf-8")
    ).hexdigest()  # Store only a deterministic hash of the refresh token.
