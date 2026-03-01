"""
Pydantic schemas for Crop model
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.crop import CropStatus, CropCategory


# Shared properties
class CropBase(BaseModel):
    """Base crop schema"""
    name: str = Field(..., max_length=100)
    variety: Optional[str] = Field(None, max_length=100)
    category: CropCategory = CropCategory.VEGETABLE
    plot_number: Optional[str] = Field(None, max_length=50)
    planting_area: Optional[float] = None
    planting_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None
    expected_yield: Optional[float] = None
    notes: Optional[str] = None


# Properties to receive on crop creation
class CropCreate(CropBase):
    """Crop creation schema"""
    farm_id: int


# Properties to receive on crop update
class CropUpdate(BaseModel):
    """Crop update schema"""
    name: Optional[str] = Field(None, max_length=100)
    variety: Optional[str] = None
    category: Optional[CropCategory] = None
    plot_number: Optional[str] = None
    planting_area: Optional[float] = None
    planting_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None
    actual_harvest_date: Optional[date] = None
    status: Optional[CropStatus] = None
    growth_stage: Optional[str] = None
    growth_days: Optional[int] = None
    expected_yield: Optional[float] = None
    actual_yield: Optional[float] = None
    notes: Optional[str] = None


# Properties shared by models stored in DB
class CropInDBBase(CropBase):
    """Base schema for crop in database"""
    id: int
    farm_id: int
    user_id: int
    status: CropStatus
    growth_stage: Optional[str] = None
    growth_days: int
    actual_harvest_date: Optional[date] = None
    actual_yield: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Additional properties to return via API
class Crop(CropInDBBase):
    """Crop response schema"""
    pass


# Crop with farm info
class CropWithFarm(Crop):
    """Crop with farm information"""
    farm_name: Optional[str] = None


# List response
class CropListResponse(BaseModel):
    """Crop list response"""
    total: int
    items: List[Crop]


# Crop statistics
class CropStats(BaseModel):
    """Crop statistics"""
    total: int
    by_status: dict
    by_category: dict
