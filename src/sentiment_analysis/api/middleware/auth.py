"""
Autenticação JWT para a API.

ponytail: Implementação básica - expandir para produção.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from jwt import PyJWTError

from ...config import settings


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Cria token de acesso JWT.

    Args:
        data: Dados a codificar no token
        expires_delta: Duração do token

    Returns:
        str: Token JWT
    """
    key = settings.jwt_secret_key
    if not key or len(key.encode("utf-8")) < 32:
        raise RuntimeError("JWT não configurado")
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, key, algorithm=settings.jwt_algorithm)


def verify_token(token: str) -> Optional[dict]:
    """
    Verifica e decodifica token JWT.

    Args:
        token: Token JWT

    Returns:
        dict: Dados do token ou None se inválido
    """
    key = settings.jwt_secret_key
    if not key or len(key.encode("utf-8")) < 32:
        return None
    try:
        payload = jwt.decode(token, key, algorithms=[settings.jwt_algorithm], options={"require": ["exp"]})
        return payload
    except PyJWTError:
        return None