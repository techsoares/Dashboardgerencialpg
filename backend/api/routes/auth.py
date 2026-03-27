"""Rota de autenticação — Google OAuth2 → JWT interno."""

from fastapi import APIRouter

from backend.core.security import (
    create_access_token,
    enforce_corporate_domain,
    verify_google_token,
)
from backend.schemas.auth import AuthResponse, GoogleAuthRequest, UserInfo

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/google", response_model=AuthResponse)
async def login_with_google(body: GoogleAuthRequest) -> AuthResponse:
    """Recebe o token OAuth do Google, valida, aplica regra de domínio
    e emite um JWT interno para o frontend.

    Fluxo:
      1. Verifica criptograficamente o ID token do Google.
      2. Extrai o e-mail e valida o domínio corporativo (InfoSec).
      3. Gera JWT interno (HS256, 8h de expiração).
      4. Retorna access_token + dados do usuário.
    """
    # 1. Validação do token Google
    id_info = await verify_google_token(body.credential)

    # 2. Extração dos dados do usuário
    user = UserInfo(
        email=id_info.get("email", ""),
        name=id_info.get("name", ""),
        picture=id_info.get("picture"),
        given_name=id_info.get("given_name"),
        family_name=id_info.get("family_name"),
        hd=id_info.get("hd"),
    )

    # 3. Regra InfoSec — Rejeição rígida de domínio
    enforce_corporate_domain(user.email)

    # 4. Emissão do JWT interno
    access_token = create_access_token(user)

    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=user,
    )
