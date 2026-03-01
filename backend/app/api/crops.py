"""
Crop management API endpoints
"""
from typing import Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.farm import Farm
from app.models.crop import Crop, CropStatus, CropCategory
from app.schemas.crop import (
    Crop as CropOut, CropCreate, CropUpdate, CropWithFarm, CropListResponse, CropStats
)

router = APIRouter(prefix="/crops", tags=["Crops"])


@router.get("", response_model=CropListResponse)
async def get_crops(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    farm_id: Optional[int] = None,
    status: Optional[CropStatus] = None,
    category: Optional[CropCategory] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of crops"""
    query = select(Crop).where(Crop.user_id == current_user.id)

    if farm_id:
        query = query.where(Crop.farm_id == farm_id)
    if status:
        query = query.where(Crop.status == status)
    if category:
        query = query.where(Crop.category == category)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(Crop.created_at.desc())
    result = await db.execute(query)
    crops = result.scalars().all()

    return CropListResponse(total=total or 0, items=crops)


@router.get("/stats", response_model=CropStats)
async def get_crop_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get crop statistics"""
    result = await db.execute(
        select(Crop).where(Crop.user_id == current_user.id)
    )
    crops = result.scalars().all()

    total = len(crops)

    # Count by status
    by_status = {}
    for crop in crops:
        status_val = crop.status.value
        by_status[status_val] = by_status.get(status_val, 0) + 1

    # Count by category
    by_category = {}
    for crop in crops:
        cat_val = crop.category.value
        by_category[cat_val] = by_category.get(cat_val, 0) + 1

    return CropStats(total=total, by_status=by_status, by_category=by_category)


@router.get("/{crop_id}", response_model=CropWithFarm)
async def get_crop(
    crop_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get crop by ID with farm info"""
    result = await db.execute(
        select(Crop, Farm.name)
        .join(Farm)
        .where(Crop.id == crop_id, Crop.user_id == current_user.id)
    )
    row = result.one_or_none()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crop not found"
        )

    crop, farm_name = row
    return CropWithFarm(**crop.__dict__, farm_name=farm_name)


@router.post("", response_model=CropOut, status_code=status.HTTP_201_CREATED)
async def create_crop(
    crop_create: CropCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new crop record"""
    # Verify farm access
    result = await db.execute(
        select(Farm).where(Farm.id == crop_create.farm_id, Farm.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    crop = Crop(**crop_create.model_dump(), user_id=current_user.id)
    db.add(crop)
    await db.commit()
    await db.refresh(crop)

    return crop


@router.put("/{crop_id}", response_model=CropOut)
async def update_crop(
    crop_id: int,
    crop_update: CropUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update crop"""
    result = await db.execute(
        select(Crop).where(Crop.id == crop_id, Crop.user_id == current_user.id)
    )
    crop = result.scalar_one_or_none()

    if not crop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crop not found"
        )

    update_data = crop_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(crop, field, value)

    await db.commit()
    await db.refresh(crop)

    return crop


@router.delete("/{crop_id}")
async def delete_crop(
    crop_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete crop"""
    result = await db.execute(
        select(Crop).where(Crop.id == crop_id, Crop.user_id == current_user.id)
    )
    crop = result.scalar_one_or_none()

    if not crop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crop not found"
        )

    await db.delete(crop)
    await db.commit()

    return {"message": "Crop deleted successfully"}
