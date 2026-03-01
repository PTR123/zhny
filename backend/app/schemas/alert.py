"""
Pydantic schemas for Alert model
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.alert import AlertLevel, AlertStatus, AlertType


# Alert Threshold schemas
class AlertThresholdBase(BaseModel):
    """Base alert threshold schema"""
    name: str = Field(..., max_length=100)
    alert_type: AlertType
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    unit: Optional[str] = Field(None, max_length=20)
    notify_email: int = 1
    notify_sms: int = 0
    notify_wechat: int = 0


class AlertThresholdCreate(AlertThresholdBase):
    """Alert threshold creation schema"""
    farm_id: int


class AlertThresholdUpdate(BaseModel):
    """Alert threshold update schema"""
    name: Optional[str] = Field(None, max_length=100)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    unit: Optional[str] = None
    notify_email: Optional[int] = None
    notify_sms: Optional[int] = None
    notify_wechat: Optional[int] = None
    is_active: Optional[int] = None


class AlertThresholdInDB(AlertThresholdBase):
    """Alert threshold in database schema"""
    id: int
    farm_id: int
    is_active: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AlertThreshold(AlertThresholdInDB):
    """Alert threshold response schema"""
    pass


# Alert schemas
class AlertBase(BaseModel):
    """Base alert schema"""
    title: str = Field(..., max_length=200)
    message: str
    alert_type: AlertType
    alert_level: AlertLevel = AlertLevel.WARNING


class AlertCreate(AlertBase):
    """Alert creation schema"""
    farm_id: Optional[int] = None
    device_id: Optional[int] = None
    trigger_value: Optional[float] = None
    threshold_value: Optional[float] = None
    user_id: int


class AlertUpdate(BaseModel):
    """Alert update schema"""
    status: Optional[AlertStatus] = None
    notes: Optional[str] = None


class AlertInDBBase(AlertBase):
    """Base schema for alert in database"""
    id: int
    status: AlertStatus
    farm_id: Optional[int] = None
    device_id: Optional[int] = None
    trigger_value: Optional[float] = None
    threshold_value: Optional[float] = None
    user_id: int
    triggered_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class Alert(AlertInDBBase):
    """Alert response schema"""
    pass


# Alert with related info
class AlertWithDetails(Alert):
    """Alert with farm and device information"""
    farm_name: Optional[str] = None
    device_name: Optional[str] = None


# List responses
class AlertListResponse(BaseModel):
    """Alert list response"""
    total: int
    items: List[Alert]


class AlertThresholdListResponse(BaseModel):
    """Alert threshold list response"""
    total: int
    items: List[AlertThreshold]


# Alert statistics
class AlertStats(BaseModel):
    """Alert statistics"""
    total: int
    active: int
    by_level: dict
    by_type: dict
