"""
AI Decision Model
"""
import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship

from app.core.database import Base


class DecisionType(str, enum.Enum):
    """Decision types for AI recommendations"""
    IRRIGATION = "irrigation"            # 灌溉决策
    FERTILIZATION = "fertilization"      # 施肥建议
    PEST_CONTROL = "pest_control"        # 病虫害防治
    HARVEST = "harvest"                  # 采收时机
    YIELD_PREDICTION = "yield_prediction"  # 产量预测
    PLANTING = "planting"                # 种植建议


class DecisionStatus(str, enum.Enum):
    """Status of AI decisions"""
    PENDING = "pending"      # 待执行
    EXECUTED = "executed"    # 已执行
    DISMISSED = "dismissed"  # 已忽略
    EXPIRED = "expired"      # 已过期


class AIDecision(Base):
    """AI Decision model for storing intelligent recommendations"""
    __tablename__ = "ai_decisions"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_id = Column(Integer, ForeignKey("crops.id", ondelete="SET NULL"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="SET NULL"), nullable=True)

    decision_type = Column(Enum(DecisionType), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=False)  # 具体建议内容

    action_params = Column(JSON, nullable=True)    # 可执行参数 JSON
    confidence = Column(Float, nullable=False)     # 置信度 0-1
    priority = Column(Integer, default=3)          # 优先级 1-5 (5最高)

    status = Column(Enum(DecisionStatus), default=DecisionStatus.PENDING, index=True)

    # 决策输入数据快照
    input_data = Column(JSON, nullable=True)       # 传感器数据快照
    weather_data = Column(JSON, nullable=True)     # 天气数据

    # 执行相关
    executed_at = Column(DateTime, nullable=True)
    execution_result = Column(Text, nullable=True)

    # 有效期
    valid_until = Column(DateTime, nullable=True)

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # 关系
    farm = relationship("Farm", back_populates="ai_decisions")
    crop = relationship("Crop", back_populates="ai_decisions")
    device = relationship("Device", back_populates="ai_decisions")

    def __repr__(self):
        return f"<AIDecision(id={self.id}, type={self.decision_type}, status={self.status})>"
