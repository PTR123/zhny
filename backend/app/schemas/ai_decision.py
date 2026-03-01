"""
AI Decision Schemas
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict

from app.models.ai_decision import DecisionType, DecisionStatus


# ==================== Base Schemas ====================

class AIDecisionBase(BaseModel):
    """Base schema for AI Decision"""
    decision_type: DecisionType
    title: str
    description: Optional[str] = None
    recommendation: str
    action_params: Optional[Dict[str, Any]] = None
    confidence: float
    priority: int = 3


class AIDecisionCreate(AIDecisionBase):
    """Schema for creating a new AI Decision"""
    farm_id: int
    crop_id: Optional[int] = None
    device_id: Optional[int] = None
    input_data: Optional[Dict[str, Any]] = None
    weather_data: Optional[Dict[str, Any]] = None
    valid_until: Optional[datetime] = None


class AIDecisionUpdate(BaseModel):
    """Schema for updating an AI Decision"""
    title: Optional[str] = None
    description: Optional[str] = None
    recommendation: Optional[str] = None
    action_params: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    priority: Optional[int] = None
    status: Optional[DecisionStatus] = None
    execution_result: Optional[str] = None


# ==================== Response Schemas ====================

class AIDecisionInDBBase(AIDecisionBase):
    """Base schema for AI Decision in database"""
    id: int
    farm_id: int
    crop_id: Optional[int] = None
    device_id: Optional[int] = None
    status: DecisionStatus
    input_data: Optional[Dict[str, Any]] = None
    weather_data: Optional[Dict[str, Any]] = None
    executed_at: Optional[datetime] = None
    execution_result: Optional[str] = None
    valid_until: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AIDecision(AIDecisionInDBBase):
    """Schema for AI Decision response"""
    pass


class AIDecisionWithDetails(AIDecision):
    """Schema for AI Decision with related entity details"""
    farm_name: Optional[str] = None
    crop_name: Optional[str] = None
    device_name: Optional[str] = None


class AIDecisionListResponse(BaseModel):
    """Schema for paginated AI Decision list response"""
    total: int
    items: List[AIDecision]


# ==================== Stats Schemas ====================

class AIDecisionStats(BaseModel):
    """Schema for AI Decision statistics"""
    total: int
    pending: int
    executed: int
    dismissed: int
    expired: int
    by_type: Dict[str, int]
    by_priority: Dict[str, int]


# ==================== Generate Request ====================

class AIDecisionGenerateRequest(BaseModel):
    """Schema for requesting AI decision generation"""
    farm_id: Optional[int] = None  # If None, generate for all user's farms
    decision_types: Optional[List[DecisionType]] = None  # If None, generate all types
    force_regenerate: bool = False  # Force regenerate even if recent exists


class AIDecisionGenerateResponse(BaseModel):
    """Schema for AI decision generation response"""
    generated_count: int
    decisions: List[AIDecision]
    message: str


# ==================== Execute Request ====================

class AIDecisionExecuteRequest(BaseModel):
    """Schema for executing an AI decision"""
    result_notes: Optional[str] = None  # User notes about execution
