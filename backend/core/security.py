import time
import uuid
import jwt
from fastapi import HTTPException, status
from models import User


JWT_SECRET = "dev-secret-change-me-lab2-asset-platform"
JWT_ALG = "HS256"

ACCESS_TTL_SECONDS = 600
REFRESH_TTL_SECONDS = 60 * 60 * 24 * 7


def create_access_token(user: User) -> str:
    now = int(time.time())
    payload = {
        "sub": user.username,
        "role": user.role.value,
        "type": "access",
        "iat": now,
        "exp": now + ACCESS_TTL_SECONDS,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def create_refresh_token(user: User) -> tuple[str, str]:
    now = int(time.time())
    jti = uuid.uuid4().hex
    payload = {
        "sub": user.username,
        "role": user.role.value,
        "type": "refresh",
        "jti": jti,
        "iat": now,
        "exp": now + REFRESH_TTL_SECONDS,
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)
    return token, jti


def decode_token(token: str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if payload.get("type") != expected_type:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    return payload
