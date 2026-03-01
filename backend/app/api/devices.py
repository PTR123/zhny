"""
Device management API endpoints
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.farm import Farm
from app.models.device import Device, DeviceStatus, DeviceType
from app.schemas.device import (
    Device as DeviceOut, DeviceCreate, DeviceUpdate, DeviceControl,
    DeviceListResponse, DeviceStats
)

router = APIRouter(prefix="/devices", tags=["Devices"])


async def check_farm_access(farm_id: int, user_id: int, db: AsyncSession):
    """Check if user has access to the farm"""
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == user_id)
    )
    return result.scalar_one_or_none() is not None


@router.get("", response_model=DeviceListResponse)
async def get_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    farm_id: Optional[int] = None,
    device_type: Optional[DeviceType] = None,
    status: Optional[DeviceStatus] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of devices"""
    query = select(Device).join(Farm).where(Farm.owner_id == current_user.id)

    if farm_id:
        query = query.where(Device.farm_id == farm_id)
    if device_type:
        query = query.where(Device.device_type == device_type)
    if status:
        query = query.where(Device.status == status)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(Device.created_at.desc())
    result = await db.execute(query)
    devices = result.scalars().all()

    return DeviceListResponse(total=total or 0, items=devices)


@router.get("/stats", response_model=DeviceStats)
async def get_device_stats(
    farm_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get device statistics"""
    query = select(Device).join(Farm).where(Farm.owner_id == current_user.id)
    if farm_id:
        query = query.where(Device.farm_id == farm_id)

    result = await db.execute(query)
    devices = result.scalars().all()

    total = len(devices)
    online = sum(1 for d in devices if d.status == DeviceStatus.ONLINE)
    offline = sum(1 for d in devices if d.status == DeviceStatus.OFFLINE)
    fault = sum(1 for d in devices if d.status == DeviceStatus.FAULT)

    return DeviceStats(total=total, online=online, offline=offline, fault=fault)


@router.get("/{device_id}", response_model=DeviceOut)
async def get_device(
    device_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get device by ID"""
    result = await db.execute(
        select(Device).join(Farm).where(
            Device.id == device_id,
            Farm.owner_id == current_user.id
        )
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    return device


@router.post("", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(
    device_create: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new device"""
    # Check farm access
    if not await check_farm_access(device_create.farm_id, current_user.id, db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    # Check if code exists
    result = await db.execute(select(Device).where(Device.code == device_create.code))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device code already exists"
        )

    # Check if serial number exists
    result = await db.execute(select(Device).where(Device.device_sn == device_create.device_sn))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device serial number already exists"
        )

    device = Device(**device_create.model_dump())
    db.add(device)
    await db.commit()
    await db.refresh(device)

    return device


@router.put("/{device_id}", response_model=DeviceOut)
async def update_device(
    device_id: int,
    device_update: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update device"""
    result = await db.execute(
        select(Device).join(Farm).where(
            Device.id == device_id,
            Farm.owner_id == current_user.id
        )
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    update_data = device_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(device, field, value)

    await db.commit()
    await db.refresh(device)

    return device


@router.post("/{device_id}/control", response_model=DeviceOut)
async def control_device(
    device_id: int,
    control: DeviceControl,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Control device (for controllers)"""
    result = await db.execute(
        select(Device).join(Farm).where(
            Device.id == device_id,
            Farm.owner_id == current_user.id
        )
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    if control.value is not None:
        # Validate value range
        if device.min_value is not None and control.value < device.min_value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Value must be >= {device.min_value}"
            )
        if device.max_value is not None and control.value > device.max_value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Value must be <= {device.max_value}"
            )
        device.current_value = control.value

    if control.mode is not None:
        device.mode = control.mode

    await db.commit()
    await db.refresh(device)

    return device


@router.delete("/{device_id}")
async def delete_device(
    device_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete device"""
    result = await db.execute(
        select(Device).join(Farm).where(
            Device.id == device_id,
            Farm.owner_id == current_user.id
        )
    )
    device = result.scalar_one_or_none()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    await db.delete(device)
    await db.commit()

    return {"message": "Device deleted successfully"}
