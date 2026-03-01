"""
Sensor data API endpoints
"""
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.farm import Farm
from app.models.device import Device
from app.models.sensor_data import SensorData
from app.schemas.sensor_data import (
    SensorData as SensorDataOut, SensorDataCreate, SensorDataListResponse,
    RealtimeSensorData, SensorDataStats, TimeSeriesPoint, TimeSeriesResponse
)

router = APIRouter(prefix="/sensor-data", tags=["Sensor Data"])


@router.get("/realtime", response_model=list[RealtimeSensorData])
async def get_realtime_data(
    farm_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get real-time sensor data for all devices"""
    # Get devices with their latest data
    query = (
        select(Device, Farm)
        .join(Farm)
        .where(Farm.owner_id == current_user.id, Device.is_active == True)
    )
    if farm_id:
        query = query.where(Device.farm_id == farm_id)

    result = await db.execute(query)
    device_farm_pairs = result.all()

    realtime_data = []
    for device, farm in device_farm_pairs:
        # Get latest sensor data for this device
        latest_data = await db.execute(
            select(SensorData)
            .where(SensorData.device_id == device.id)
            .order_by(SensorData.recorded_at.desc())
            .limit(1)
        )
        sensor_record = latest_data.scalar_one_or_none()

        realtime_data.append(RealtimeSensorData(
            device_id=device.id,
            device_name=device.name,
            device_type=device.device_type.value,
            farm_id=farm.id,
            farm_name=farm.name,
            temperature=sensor_record.temperature if sensor_record else None,
            humidity=sensor_record.humidity if sensor_record else None,
            soil_moisture=sensor_record.soil_moisture if sensor_record else None,
            soil_ph=sensor_record.soil_ph if sensor_record else None,
            light_intensity=sensor_record.light_intensity if sensor_record else None,
            co2=sensor_record.co2 if sensor_record else None,
            wind_speed=sensor_record.wind_speed if sensor_record else None,
            rainfall=sensor_record.rainfall if sensor_record else None,
            recorded_at=sensor_record.recorded_at if sensor_record else device.last_seen,
            device_status=device.status.value
        ))

    return realtime_data


@router.get("/history", response_model=SensorDataListResponse)
async def get_history_data(
    device_id: Optional[int] = None,
    farm_id: Optional[int] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get historical sensor data"""
    query = (
        select(SensorData)
        .join(Device)
        .join(Farm)
        .where(Farm.owner_id == current_user.id)
    )

    if device_id:
        query = query.where(SensorData.device_id == device_id)
    if farm_id:
        query = query.where(SensorData.farm_id == farm_id)
    if start_time:
        query = query.where(SensorData.recorded_at >= start_time)
    if end_time:
        query = query.where(SensorData.recorded_at <= end_time)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(SensorData.recorded_at.desc())
    result = await db.execute(query)
    data = result.scalars().all()

    return SensorDataListResponse(total=total or 0, items=data)


@router.get("/timeseries", response_model=TimeSeriesResponse)
async def get_timeseries_data(
    device_id: int,
    metric: str = Query(..., description="Metric name: temperature, humidity, soil_moisture, etc."),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get time series data for a specific metric (for charts)"""
    # Verify device access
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

    # Default time range: last 24 hours
    if not start_time:
        start_time = datetime.utcnow() - timedelta(hours=24)
    if not end_time:
        end_time = datetime.utcnow()

    # Validate metric
    valid_metrics = [
        "temperature", "humidity", "soil_moisture", "soil_ph",
        "light_intensity", "co2", "wind_speed", "rainfall"
    ]
    if metric not in valid_metrics:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid metric. Valid metrics: {', '.join(valid_metrics)}"
        )

    # Query time series data
    query = (
        select(SensorData)
        .where(
            SensorData.device_id == device_id,
            SensorData.recorded_at >= start_time,
            SensorData.recorded_at <= end_time
        )
        .order_by(SensorData.recorded_at.asc())
    )
    result = await db.execute(query)
    data = result.scalars().all()

    points = [
        TimeSeriesPoint(time=d.recorded_at, value=getattr(d, metric))
        for d in data
        if getattr(d, metric) is not None
    ]

    # Unit mapping
    unit_map = {
        "temperature": "°C",
        "humidity": "%",
        "soil_moisture": "%",
        "soil_ph": "pH",
        "light_intensity": "lux",
        "co2": "ppm",
        "wind_speed": "m/s",
        "rainfall": "mm"
    }

    return TimeSeriesResponse(
        metric=metric,
        unit=unit_map.get(metric),
        data=points
    )


@router.get("/stats", response_model=SensorDataStats)
async def get_sensor_stats(
    farm_id: int,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get sensor data statistics for a farm"""
    # Verify farm access
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found"
        )

    # Default time range: last 24 hours
    if not start_time:
        start_time = datetime.utcnow() - timedelta(hours=24)
    if not end_time:
        end_time = datetime.utcnow()

    # Query statistics
    query = (
        select(
            func.avg(SensorData.temperature).label("avg_temperature"),
            func.avg(SensorData.humidity).label("avg_humidity"),
            func.avg(SensorData.soil_moisture).label("avg_soil_moisture"),
            func.max(SensorData.temperature).label("max_temperature"),
            func.min(SensorData.temperature).label("min_temperature"),
            func.max(SensorData.humidity).label("max_humidity"),
            func.min(SensorData.humidity).label("min_humidity"),
        )
        .where(
            SensorData.farm_id == farm_id,
            SensorData.recorded_at >= start_time,
            SensorData.recorded_at <= end_time
        )
    )

    result = await db.execute(query)
    stats = result.one()

    return SensorDataStats(
        avg_temperature=stats.avg_temperature,
        avg_humidity=stats.avg_humidity,
        avg_soil_moisture=stats.avg_soil_moisture,
        max_temperature=stats.max_temperature,
        min_temperature=stats.min_temperature,
        max_humidity=stats.max_humidity,
        min_humidity=stats.min_humidity
    )


@router.post("", response_model=SensorDataOut, status_code=status.HTTP_201_CREATED)
async def create_sensor_data(
    data_create: SensorDataCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create sensor data record (for testing/manual input)"""
    # Verify device access
    result = await db.execute(
        select(Device).join(Farm).where(
            Device.id == data_create.device_id,
            Farm.owner_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    data = SensorData(**data_create.model_dump())
    db.add(data)
    await db.commit()
    await db.refresh(data)

    return data
