"""
Pydantic schemas for SensorData model
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# Shared properties
class SensorDataBase(BaseModel):
    """Base sensor data schema"""
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    soil_ph: Optional[float] = None
    light_intensity: Optional[float] = None
    co2: Optional[float] = None
    wind_speed: Optional[float] = None
    rainfall: Optional[float] = None
    battery_level: Optional[float] = None
    signal_strength: Optional[int] = None


# Properties to receive on sensor data creation
class SensorDataCreate(SensorDataBase):
    """Sensor data creation schema"""
    device_id: int
    farm_id: int
    recorded_at: Optional[datetime] = None


# Properties shared by models stored in DB
class SensorDataInDB(SensorDataBase):
    """Sensor data in database schema"""
    id: int
    device_id: int
    farm_id: int
    recorded_at: datetime

    class Config:
        from_attributes = True


# Response schema
class SensorData(SensorDataInDB):
    """Sensor data response schema"""
    pass


# List response
class SensorDataListResponse(BaseModel):
    """Sensor data list response"""
    total: int
    items: List[SensorData]


# Real-time sensor data response
class RealtimeSensorData(BaseModel):
    """Real-time sensor data with device info"""
    device_id: int
    device_name: str
    device_type: str
    farm_id: int
    farm_name: str
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    soil_ph: Optional[float] = None
    light_intensity: Optional[float] = None
    co2: Optional[float] = None
    wind_speed: Optional[float] = None
    rainfall: Optional[float] = None
    recorded_at: datetime
    device_status: str


# Sensor data statistics
class SensorDataStats(BaseModel):
    """Sensor data statistics"""
    avg_temperature: Optional[float] = None
    avg_humidity: Optional[float] = None
    avg_soil_moisture: Optional[float] = None
    max_temperature: Optional[float] = None
    min_temperature: Optional[float] = None
    max_humidity: Optional[float] = None
    min_humidity: Optional[float] = None


# Time series data point
class TimeSeriesPoint(BaseModel):
    """Time series data point"""
    time: datetime
    value: Optional[float] = None


# Time series response
class TimeSeriesResponse(BaseModel):
    """Time series response for charts"""
    metric: str
    unit: Optional[str] = None
    data: List[TimeSeriesPoint]
