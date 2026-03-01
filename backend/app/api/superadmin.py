"""
Superadmin management API endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_superadmin
from app.models.user import User, UserRole
from app.models.farm import Farm
from app.models.device import Device
from app.models.alert import Alert
from app.models.sensor_data import SensorData

router = APIRouter(prefix="/superadmin", tags=["Superadmin"])


@router.get("/dashboard")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Get overall system statistics for superadmin dashboard"""
    # Count users by role
    user_counts = {}
    for role in [UserRole.SUPERADMIN, UserRole.ADMIN, UserRole.MANAGER, UserRole.USER]:
        result = await db.execute(select(func.count()).select_from(User).where(User.role == role))
        user_counts[role.value] = await result.scalar()

    # Count farms
    result = await db.execute(select(func.count()).select_from(Farm))
    farm_count = await result.scalar()

    # Count devices
    result = await db.execute(select(func.count()).select_from(Device))
    device_count = await result.scalar()

    # Count active alerts
    result = await db.execute(select(func.count()).select_from(Alert).where(Alert.is_active == True))
    active_alerts = await result.scalar()

    # Recent users (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    result = await db.execute(
        select(func.count()).select_from(User).where(User.created_at >= week_ago)
    )
    new_users_week = await result.scalar()

    # Sensor data points in last 24 hours
    day_ago = datetime.utcnow() - timedelta(days=1)
    result = await db.execute(
        select(func.count()).select_from(SensorData).where(SensorData.timestamp >= day_ago)
    )
    sensor_data_count = await result.scalar()

    return {
        "user_counts": user_counts,
        "farm_count": farm_count,
        "device_count": device_count,
        "active_alerts": active_alerts,
        "new_users_week": new_users_week,
        "sensor_data_count": sensor_data_count
    }


@router.get("/users")
async def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    role: UserRole = None,
    is_active: bool = None,
    search: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Get all users with advanced filtering (superadmin only)"""
    query = select(User)

    if role:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if search:
        query = query.where(
            or_(
                User.username.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%")
            )
        )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
    result = await db.execute(query)
    users = result.scalars().all()

    return {
        "total": total,
        "items": users
    }


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    role: UserRole,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Update user role (superadmin only)"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Cannot change your own role
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )

    user.role = role
    await db.commit()
    await db.refresh(user)

    return {"message": "User role updated successfully", "user": user}


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Activate/deactivate user (superadmin only)"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Cannot deactivate yourself
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate yourself"
        )

    user.is_active = is_active
    await db.commit()
    await db.refresh(user)

    return {"message": "User status updated successfully", "user": user}


@router.get("/farms")
async def get_all_farms(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Get all farms in the system (superadmin only)"""
    result = await db.execute(select(func.count()).select_from(Farm))
    total = await result.scalar()

    query = select(Farm).offset(skip).limit(limit).order_by(Farm.created_at.desc())
    result = await db.execute(query)
    farms = result.scalars().all()

    return {
        "total": total,
        "items": farms
    }


@router.get("/devices")
async def get_all_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Get all devices in the system (superadmin only)"""
    query = select(Device)

    if status:
        query = query.where(Device.status == status)

    result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = await result.scalar()

    query = query.offset(skip).limit(limit).order_by(Device.created_at.desc())
    result = await db.execute(query)
    devices = result.scalars().all()

    return {
        "total": total,
        "items": devices
    }


@router.get("/alerts")
async def get_all_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_active: bool = None,
    severity: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_superadmin)
):
    """Get all alerts in the system (superadmin only)"""
    query = select(Alert)

    if is_active is not None:
        query = query.where(Alert.is_active == is_active)
    if severity:
        query = query.where(Alert.severity == severity)

    result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = await result.scalar()

    query = query.offset(skip).limit(limit).order_by(Alert.created_at.desc())
    result = await db.execute(query)
    alerts = result.scalars().all()

    return {
        "total": total,
        "items": alerts
    }
