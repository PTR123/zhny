"""
Alert management API endpoints
"""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.farm import Farm
from app.models.device import Device
from app.models.alert import Alert, AlertThreshold, AlertLevel, AlertStatus, AlertType
from app.schemas.alert import (
    Alert as AlertOut, AlertCreate, AlertUpdate, AlertWithDetails, AlertListResponse, AlertStats,
    AlertThreshold as AlertThresholdOut, AlertThresholdCreate, AlertThresholdUpdate, AlertThresholdListResponse
)

router = APIRouter(prefix="/alerts", tags=["Alerts"])


# ==================== Alert Endpoints ====================

@router.get("", response_model=AlertListResponse)
async def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    farm_id: Optional[int] = None,
    level: Optional[AlertLevel] = None,
    alert_status: Optional[AlertStatus] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of alerts"""
    query = select(Alert).where(Alert.user_id == current_user.id)

    if farm_id:
        query = query.where(Alert.farm_id == farm_id)
    if level:
        query = query.where(Alert.alert_level == level)
    if alert_status:
        query = query.where(Alert.status == alert_status)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(Alert.triggered_at.desc())
    result = await db.execute(query)
    alerts = result.scalars().all()

    return AlertListResponse(total=total or 0, items=alerts)


@router.get("/stats", response_model=AlertStats)
async def get_alert_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get alert statistics"""
    result = await db.execute(
        select(Alert).where(Alert.user_id == current_user.id)
    )
    alerts = result.scalars().all()

    total = len(alerts)
    active = sum(1 for a in alerts if a.status == AlertStatus.ACTIVE)

    # Count by level
    by_level = {}
    for alert in alerts:
        level_val = alert.alert_level.value
        by_level[level_val] = by_level.get(level_val, 0) + 1

    # Count by type
    by_type = {}
    for alert in alerts:
        type_val = alert.alert_type.value
        by_type[type_val] = by_type.get(type_val, 0) + 1

    return AlertStats(total=total, active=active, by_level=by_level, by_type=by_type)


@router.get("/{alert_id}", response_model=AlertWithDetails)
async def get_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get alert by ID with details"""
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )

    # Get related farm and device names
    farm_name = None
    device_name = None

    if alert.farm_id:
        farm_result = await db.execute(select(Farm).where(Farm.id == alert.farm_id))
        farm = farm_result.scalar_one_or_none()
        farm_name = farm.name if farm else None

    if alert.device_id:
        device_result = await db.execute(select(Device).where(Device.id == alert.device_id))
        device = device_result.scalar_one_or_none()
        device_name = device.name if device else None

    return AlertWithDetails(
        **alert.__dict__,
        farm_name=farm_name,
        device_name=device_name
    )


@router.put("/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Acknowledge an alert"""
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )

    alert.status = AlertStatus.ACKNOWLEDGED
    alert.acknowledged_at = datetime.utcnow()
    await db.commit()
    await db.refresh(alert)

    return alert


@router.put("/{alert_id}/resolve", response_model=AlertOut)
async def resolve_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Resolve an alert"""
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )

    alert.status = AlertStatus.RESOLVED
    alert.resolved_at = datetime.utcnow()
    await db.commit()
    await db.refresh(alert)

    return alert


# ==================== Alert Threshold Endpoints ====================

@router.get("/thresholds", response_model=AlertThresholdListResponse)
async def get_thresholds(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    farm_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of alert thresholds"""
    query = (
        select(AlertThreshold)
        .join(Farm)
        .where(Farm.owner_id == current_user.id)
    )

    if farm_id:
        query = query.where(AlertThreshold.farm_id == farm_id)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(AlertThreshold.created_at.desc())
    result = await db.execute(query)
    thresholds = result.scalars().all()

    return AlertThresholdListResponse(total=total or 0, items=thresholds)


@router.post("/thresholds", response_model=AlertThresholdOut, status_code=status.HTTP_201_CREATED)
async def create_threshold(
    threshold_create: AlertThresholdCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new alert threshold"""
    # Verify farm access
    result = await db.execute(
        select(Farm).where(Farm.id == threshold_create.farm_id, Farm.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    threshold = AlertThreshold(**threshold_create.model_dump())
    db.add(threshold)
    await db.commit()
    await db.refresh(threshold)

    return threshold


@router.put("/thresholds/{threshold_id}", response_model=AlertThresholdOut)
async def update_threshold(
    threshold_id: int,
    threshold_update: AlertThresholdUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update alert threshold"""
    result = await db.execute(
        select(AlertThreshold).join(Farm).where(
            AlertThreshold.id == threshold_id,
            Farm.owner_id == current_user.id
        )
    )
    threshold = result.scalar_one_or_none()

    if not threshold:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Threshold not found"
        )

    update_data = threshold_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(threshold, field, value)

    await db.commit()
    await db.refresh(threshold)

    return threshold


@router.delete("/thresholds/{threshold_id}")
async def delete_threshold(
    threshold_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete alert threshold"""
    result = await db.execute(
        select(AlertThreshold).join(Farm).where(
            AlertThreshold.id == threshold_id,
            Farm.owner_id == current_user.id
        )
    )
    threshold = result.scalar_one_or_none()

    if not threshold:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Threshold not found"
        )

    await db.delete(threshold)
    await db.commit()

    return {"message": "Threshold deleted successfully"}
