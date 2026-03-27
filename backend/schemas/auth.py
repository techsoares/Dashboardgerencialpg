from pydantic import BaseModel, EmailStr


class GoogleAuthRequest(BaseModel):
    """Payload recebido do frontend com o token OAuth do Google."""
    credential: str


class UserInfo(BaseModel):
    """Dados do usuário extraídos do ID token do Google."""
    email: str
    name: str
    picture: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    hd: str | None = None  # hosted domain (domínio corporativo)


class AuthResponse(BaseModel):
    """Resposta da rota de autenticação."""
    access_token: str
    token_type: str = "bearer"
    user: UserInfo
