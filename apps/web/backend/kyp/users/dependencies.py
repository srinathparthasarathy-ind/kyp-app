from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from kyp.users.config import settings

bearer_scheme = HTTPBearer()


async def _verify_token(token: str) -> dict:
    from jose import JWTError

    from kyp.auth.security import decode_token

    try:
        payload = decode_token(token)
    except JWTError:
        return {"valid": False}
    if payload.get("type") != "access":
        return {"valid": False}
    return {"valid": True, "user_id": payload["sub"], "role": payload.get("role", "user")}


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    data = await _verify_token(credentials.credentials)
    if not data.get("valid"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return data["user_id"]


async def get_current_user_with_role(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    data = await _verify_token(credentials.credentials)
    if not data.get("valid"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return {"user_id": data["user_id"], "role": data.get("role", "user")}


async def require_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    data = await _verify_token(credentials.credentials)
    if not data.get("valid"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    if data.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return data["user_id"]
