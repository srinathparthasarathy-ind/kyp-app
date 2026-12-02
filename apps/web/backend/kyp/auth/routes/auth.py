import uuid
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kyp.auth.config import settings
from kyp.auth.database import get_db
from kyp.auth.models.user import RefreshToken, User
from kyp.auth.schemas import (
    AdminLoginRequest,
    GoogleAuthRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
    VerifyTokenRequest,
    VerifyTokenResponse,
)
from kyp.auth.security import (
    ADMIN_USERNAME,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_admin_credentials,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

# ─── Admin login ──────────────────────────────────────────────────────────────

ADMIN_USER_ID = "00000000-0000-0000-0000-000000000001"


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(body: AdminLoginRequest):
    if not verify_admin_credentials(body.username, body.password):
        raise HTTPException(status_code=401, detail="Invalid admin credentials")

    access_token = create_access_token(ADMIN_USER_ID, role="admin")
    refresh_token_str = create_refresh_token(ADMIN_USER_ID)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        role="admin",
    )


# ─── Google OAuth ─────────────────────────────────────────────────────────────

@router.post("/google", response_model=TokenResponse)
async def google_auth(body: GoogleAuthRequest, db: AsyncSession = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": body.id_token},
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid Google token")

    google_data = resp.json()
    email = google_data.get("email")
    google_sub = google_data.get("sub")

    if not email or not google_sub:
        raise HTTPException(status_code=401, detail="Google token missing required fields")

    # Upsert user
    user = await db.scalar(select(User).where(User.email == email))
    if not user:
        user = User(
            email=email,
            oauth_provider="google",
            oauth_sub=google_sub,
            is_verified=True,
            role="user",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    elif not user.oauth_sub:
        user.oauth_provider = "google"
        user.oauth_sub = google_sub
        user.is_verified = True
        await db.commit()

    access_token = create_access_token(str(user.id), role=user.role)
    refresh_token_str = create_refresh_token(str(user.id))

    expires_at = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=settings.refresh_token_expire_days)
    rt = RefreshToken(user_id=user.id, token=refresh_token_str, expires_at=expires_at)
    db.add(rt)
    await db.commit()

    return TokenResponse(access_token=access_token, refresh_token=refresh_token_str, role=user.role)


# ─── Email / password register + login ───────────────────────────────────────

@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(User).where(User.email == body.email))
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(email=body.email, hashed_password=hash_password(body.password), role="user")
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.email == body.email))
    if not user or not user.hashed_password or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    access_token = create_access_token(str(user.id), role=user.role)
    refresh_token_str = create_refresh_token(str(user.id))

    expires_at = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=settings.refresh_token_expire_days)
    rt = RefreshToken(user_id=user.id, token=refresh_token_str, expires_at=expires_at)
    db.add(rt)
    await db.commit()

    return TokenResponse(access_token=access_token, refresh_token=refresh_token_str, role=user.role)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_token(body.refresh_token)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")

    rt = await db.scalar(
        select(RefreshToken).where(
            RefreshToken.token == body.refresh_token,
            RefreshToken.revoked == False,  # noqa: E712
        )
    )
    if not rt:
        raise HTTPException(status_code=401, detail="Refresh token revoked or not found")

    rt.revoked = True
    user_id = uuid.UUID(payload["sub"])

    # Determine role
    user = await db.scalar(select(User).where(User.id == user_id))
    role = user.role if user else "user"

    new_access = create_access_token(str(user_id), role=role)
    new_refresh = create_refresh_token(str(user_id))

    expires_at = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=settings.refresh_token_expire_days)
    new_rt = RefreshToken(user_id=user_id, token=new_refresh, expires_at=expires_at)
    db.add(new_rt)
    await db.commit()

    return TokenResponse(access_token=new_access, refresh_token=new_refresh, role=role)


@router.post("/verify", response_model=VerifyTokenResponse)
async def verify_token(body: VerifyTokenRequest):
    # Admin virtual token (no DB lookup needed)
    if body.token:
        try:
            payload = decode_token(body.token)
            if payload.get("type") != "access":
                return VerifyTokenResponse(valid=False)
            return VerifyTokenResponse(
                valid=True,
                user_id=payload["sub"],
                role=payload.get("role", "user"),
            )
        except JWTError:
            return VerifyTokenResponse(valid=False)
    return VerifyTokenResponse(valid=False)


@router.post("/logout")
async def logout(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    rt = await db.scalar(
        select(RefreshToken).where(RefreshToken.token == body.refresh_token)
    )
    if rt:
        rt.revoked = True
        await db.commit()
    return {"message": "Logged out"}
