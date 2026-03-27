"""Dependencies compartilhadas para injeção nas rotas FastAPI."""

from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.core.security import decode_access_token

_bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> dict[str, Any]:
    """Extrai e valida o JWT do header Authorization.

    Returns:
        Payload decodificado do token (sub, name, etc.).

    Raises:
        HTTPException 401: token ausente, expirado ou inválido.
    """
    return decode_access_token(credentials.credentials)
