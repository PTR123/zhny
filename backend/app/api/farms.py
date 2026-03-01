"""
Farm management API endpoints
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole
from app.models.farm import Farm
from app.models.device import Device
from app.models.crop import Crop
from app.schemas.farm import Farm as FarmOut, FarmCreate, FarmUpdate, FarmWithDetails, FarmListResponse

router = APIRouter(prefix="/farms", tags=["Farms"])


@router.get("", response_model=FarmListResponse)
async def get_farms(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_active: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of farms"""
    query = select(Farm).where(Farm.owner_id == current_user.id)

    if is_active is not None:
        query = query.where(Farm.is_active == is_active)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(Farm.created_at.desc())
    result = await db.execute(query)
    farms = result.scalars().all()

    return FarmListResponse(total=total or 0, items=farms)


@router.get("/all", response_model=list[FarmOut])
async def get_all_farms(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all farms for dropdown selections"""
    result = await db.execute(
        select(Farm)
        .where(Farm.owner_id == current_user.id, Farm.is_active == 1)
        .order_by(Farm.name)
    )
    return result.scalars().all()


@router.get("/{farm_id}", response_model=FarmWithDetails)
async def get_farm(
    farm_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get farm by ID with details"""
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == current_user.id)
    )
    farm = result.scalar_one_or_none()

    if not farm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    # Get device count
    device_count = await db.scalar(
        select(func.count(Device.id)).where(Device.farm_id == farm_id)
    )

    # Get crop count
    crop_count = await db.scalar(
        select(func.count(Crop.id)).where(Crop.farm_id == farm_id)
    )

    return FarmWithDetails(
        **farm.__dict__,
        device_count=device_count or 0,
        crop_count=crop_count or 0
    )


@router.post("", response_model=FarmOut, status_code=status.HTTP_201_CREATED)
async def create_farm(
    farm_create: FarmCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new farm"""
    # Check if code exists
    result = await db.execute(select(Farm).where(Farm.code == farm_create.code))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Farm code already exists"
        )

    farm = Farm(
        **farm_create.model_dump(),
        owner_id=current_user.id
    )
    db.add(farm)
    await db.commit()
    await db.refresh(farm)

    return farm


@router.put("/{farm_id}", response_model=FarmOut)
async def update_farm(
    farm_id: int,
    farm_update: FarmUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update farm"""
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == current_user.id)
    )
    farm = result.scalar_one_or_none()

    if not farm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    update_data = farm_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(farm, field, value)

    await db.commit()
    await db.refresh(farm)

    return farm


@router.delete("/{farm_id}")
async def delete_farm(
    farm_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete farm"""
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == current_user.id)
    )
    farm = result.scalar_one_or_none()

    if not farm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    await db.delete(farm)
    await db.commit()

    return {"message": "Farm deleted successfully"}
