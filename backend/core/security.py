"""Security module - Google OAuth2 plus internal JWT."""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from fastapi import HTTPException, status
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from backend.core.config import settings
from backend.schemas.auth import UserInfo


async def verify_google_token(credential: str) -> dict[str, Any]:
    """Validate Google ID token and return decoded payload."""
    try:
        id_info: dict[str, Any] = google_id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            settings.google_client_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid Google token: {exc}",
        )

    if not id_info.get("email"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google token has no email claim.",
        )

    if not id_info.get("email_verified", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google email is not verified.",
        )

    return id_info


def enforce_corporate_domain(email: str) -> None:
    """Reject users outside allowed corporate domains."""
    domain = email.rsplit("@", 1)[-1].lower()
    if domain not in settings.allowed_domains:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                f"Access denied. Domain '{domain}' is not authorized. "
                "Only @pgmais.com.br and @ciclo.com.br users can access."
            ),
        )


def create_access_token(user: UserInfo) -> str:
    """Create an internal JWT signed with HS256."""
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": user.email,
        "name": user.name,
        "picture": user.picture,
        "hd": user.hd,
        "iat": now,
        "exp": now + timedelta(hours=settings.jwt_expiration_hours),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate internal JWT."""
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired. Please sign in again.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token.",
        )