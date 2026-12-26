import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash:str) -> bool:
    try:
        return password_hasher.verify(password,password_hash)
    except Exception:
        return False

def _get_jwt_secret() -> str:
    settings = get_settings()

    if settings.jwt_secret_key is None:
        raise RuntimeError("JWT_SECRET_KEY is not configured.")

    secret = settings.jwt_secret_key.get_secret_value()
    if(len(secret.encode("utf-8"))<32):
        raise RuntimeError( "JWT_SECRET_KEY must contain at least 32 bytes.")
    return secret

def create_access_token(user_id:int, expires_delta: timedelta | None= None,token_version: int = 0 ) -> str:
    settings = get_settings()

    if expires_delta is None:
        expires_delta = timedelta(minutes = settings.jwt_access_token_expire_minutes)
    now = datetime.now(timezone.utc)

    payload = {
        "sub":str(user_id),
        "iat":now,
        "exp":now+expires_delta,
        "jti":secrets.token_urlsafe(16),
        "type":"access",
        "token_version": token_version,
    }

    return jwt.encode(payload,_get_jwt_secret(),algorithm = "HS256")

def decode_access_token(token:str) -> dict[str,Any]:
    payload = jwt.decode(
        token,_get_jwt_secret(),algorithms="HS256",options={"require":["sub","iat","exp","jti","type","token_version"]}
        )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    return payload

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(64)

def hash_refresh_token(token:str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
