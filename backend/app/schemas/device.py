"""
Pydantic schemas for Device model
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.device import DeviceType, DeviceStatus, DeviceMode


# Shared properties
class DeviceBase(BaseModel):
    """Base device schema"""
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    description: Optional[str] = None
    device_type: DeviceType
    device_sn: str = Field(..., max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    unit: Optional[str] = Field(None, max_length=20)


# Properties to receive on device creation
class DeviceCreate(DeviceBase):
    """Device creation schema"""
    farm_id: int


# Properties to receive on device update
class DeviceUpdate(BaseModel):
    """Device update schema"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    mode: Optional[DeviceMode] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    unit: Optional[str] = None
    is_active: Optional[bool] = None


# Device control schema
class DeviceControl(BaseModel):
    """Device control schema"""
    value: Optional[float] = None
    mode: Optional[DeviceMode] = None


# Properties shared by models stored in DB
class DeviceInDBBase(DeviceBase):
    """Base schema for device in database"""
    id: int
    farm_id: int
    status: DeviceStatus
    mode: DeviceMode
    is_active: bool
    current_value: Optional[float] = None
    last_seen: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Additional properties to return via API
class Device(DeviceInDBBase):
    """Device response schema"""
    pass


# List response
class DeviceListResponse(BaseModel):
    """Device list response"""
    total: int
    items: List[Device]


# Device statistics
class DeviceStats(BaseModel):
    """Device statistics"""
    total: int
    online: int
    offline: int
    fault: int
