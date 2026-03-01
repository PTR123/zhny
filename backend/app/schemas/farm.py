"""
Pydantic schemas for Farm model
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.farm import FarmType


# Shared properties
class FarmBase(BaseModel):
    """Base farm schema"""
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    description: Optional[str] = None
    farm_type: FarmType = FarmType.OPEN_FIELD
    address: Optional[str] = Field(None, max_length=255)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    area: Optional[float] = None


# Properties to receive on farm creation
class FarmCreate(FarmBase):
    """Farm creation schema"""
    pass


# Properties to receive on farm update
class FarmUpdate(BaseModel):
    """Farm update schema"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    farm_type: Optional[FarmType] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    area: Optional[float] = None
    is_active: Optional[int] = None


# Properties shared by models stored in DB
class FarmInDBBase(FarmBase):
    """Base schema for farm in database"""
    id: int
    owner_id: int
    is_active: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Additional properties to return via API
class Farm(FarmInDBBase):
    """Farm response schema"""
    pass


# Farm with related data
class FarmWithDetails(Farm):
    """Farm with device count and crop count"""
    device_count: int = 0
    crop_count: int = 0


# List response
class FarmListResponse(BaseModel):
    """Farm list response"""
    total: int
    items: List[Farm]
