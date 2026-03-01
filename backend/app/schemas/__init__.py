"""
Pydantic schemas module initialization
"""
from app.schemas.user import (
    User, UserCreate, UserUpdate, UserInDB,
    Token, TokenPayload, Login, PasswordUpdate
)
from app.schemas.farm import (
    Farm, FarmCreate, FarmUpdate, FarmWithDetails, FarmListResponse
)
from app.schemas.device import (
    Device, DeviceCreate, DeviceUpdate, DeviceControl,
    DeviceListResponse, DeviceStats
)
from app.schemas.sensor_data import (
    SensorData, SensorDataCreate, SensorDataListResponse,
    RealtimeSensorData, SensorDataStats, TimeSeriesPoint, TimeSeriesResponse
)
from app.schemas.crop import (
    Crop, CropCreate, CropUpdate, CropWithFarm, CropListResponse, CropStats
)
from app.schemas.alert import (
    Alert, AlertCreate, AlertUpdate, AlertWithDetails, AlertListResponse, AlertStats,
    AlertThreshold, AlertThresholdCreate, AlertThresholdUpdate, AlertThresholdListResponse
)

__all__ = [
    # User
    "User",
    "UserCreate",
    "UserUpdate",
    "UserInDB",
    "Token",
    "TokenPayload",
    "Login",
    "PasswordUpdate",
    # Farm
    "Farm",
    "FarmCreate",
    "FarmUpdate",
    "FarmWithDetails",
    "FarmListResponse",
    # Device
    "Device",
    "DeviceCreate",
    "DeviceUpdate",
    "DeviceControl",
    "DeviceListResponse",
    "DeviceStats",
    # SensorData
    "SensorData",
    "SensorDataCreate",
    "SensorDataListResponse",
    "RealtimeSensorData",
    "SensorDataStats",
    "TimeSeriesPoint",
    "TimeSeriesResponse",
    # Crop
    "Crop",
    "CropCreate",
    "CropUpdate",
    "CropWithFarm",
    "CropListResponse",
    "CropStats",
    # Alert
    "Alert",
    "AlertCreate",
    "AlertUpdate",
    "AlertWithDetails",
    "AlertListResponse",
    "AlertStats",
    "AlertThreshold",
    "AlertThresholdCreate",
    "AlertThresholdUpdate",
    "AlertThresholdListResponse",
]
