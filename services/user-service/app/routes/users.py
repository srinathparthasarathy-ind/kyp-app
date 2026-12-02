import os
import uuid
from typing import Optional

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id, require_admin
from app.models.profile import UserProfile
from app.schemas import DemographicsCreate, DemographicsResponse, DemographicsUpdate, UserSearchResult

router = APIRouter(prefix="/users", tags=["users"])

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")


# ─── Demographics ─────────────────────────────────────────────────────────────

@router.post("/me/demographics", response_model=DemographicsResponse, status_code=status.HTTP_201_CREATED)
async def create_demographics(
    body: DemographicsCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.scalar(
        select(UserProfile).where(UserProfile.user_id == uuid.UUID(user_id))
    )
    if existing:
        raise HTTPException(status_code=409, detail="Demographics already exist — use PATCH to update")

    profile = UserProfile(user_id=uuid.UUID(user_id), **body.model_dump())
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return DemographicsResponse.from_orm_with_flags(profile)


@router.get("/me/demographics", response_model=DemographicsResponse)
async def get_my_demographics(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    profile = await db.scalar(
        select(UserProfile).where(UserProfile.user_id == uuid.UUID(user_id))
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Demographics not found")
    return DemographicsResponse.from_orm_with_flags(profile)


@router.patch("/me/demographics", response_model=DemographicsResponse)
async def update_demographics(
    body: DemographicsUpdate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    profile = await db.scalar(
        select(UserProfile).where(UserProfile.user_id == uuid.UUID(user_id))
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Demographics not found — create first")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(profile, field, value)

    await db.commit()
    await db.refresh(profile)
    return DemographicsResponse.from_orm_with_flags(profile)


# ─── Photo upload ─────────────────────────────────────────────────────────────

@router.post("/me/photo")
async def upload_photo(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are accepted")

    ext = file.filename.rsplit(".", 1)[-1] if file.filename and "." in file.filename else "jpg"
    filename = f"{user_id}.{ext}"
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    path = os.path.join(UPLOAD_DIR, filename)

    async with aiofiles.open(path, "wb") as f:
        content = await file.read()
        await f.write(content)

    return {"photo_url": f"/uploads/{filename}"}


# ─── Admin: search users ──────────────────────────────────────────────────────

@router.get("/search", response_model=list[UserSearchResult])
async def search_users(
    name: Optional[str] = Query(None),
    uid: Optional[str] = Query(None),
    gender: Optional[str] = Query(None),
    age_min: Optional[int] = Query(None),
    age_max: Optional[int] = Query(None),
    city: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    limit: int = Query(20, le=100),
    offset: int = Query(0),
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    q = select(UserProfile)

    if uid:
        try:
            q = q.where(UserProfile.user_id == uuid.UUID(uid))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid uid format")
    if name:
        q = q.where(UserProfile.full_name.ilike(f"%{name}%"))
    if gender:
        q = q.where(UserProfile.gender == gender)
    if city:
        q = q.where(UserProfile.city.ilike(f"%{city}%"))
    if country:
        q = q.where(UserProfile.country.ilike(f"%{country}%"))
    if age_min is not None:
        q = q.where(UserProfile.age >= age_min)
    if age_max is not None:
        q = q.where(UserProfile.age <= age_max)

    q = q.limit(limit).offset(offset).order_by(UserProfile.created_at.desc())
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{user_id}/demographics", response_model=DemographicsResponse)
async def get_user_demographics(
    user_id: uuid.UUID,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    profile = await db.scalar(
        select(UserProfile).where(UserProfile.user_id == user_id)
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return DemographicsResponse.from_orm_with_flags(profile)
