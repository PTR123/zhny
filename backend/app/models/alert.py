"""
Alert model for managing alerts and notifications
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class AlertLevel(str, enum.Enum):
    """Alert level enumeration"""
    INFO = "info"          # 信息
    WARNING = "warning"    # 警告
    ERROR = "error"        # 错误
    CRITICAL = "critical"  # 严重


class AlertStatus(str, enum.Enum):
    """Alert status enumeration"""
    ACTIVE = "active"      # 活动中
    ACKNOWLEDGED = "acknowledged"  # 已确认
    RESOLVED = "resolved"  # 已解决
    DISMISSED = "dismissed"  # 已忽略


class AlertType(str, enum.Enum):
    """Alert type enumeration"""
    TEMPERATURE_HIGH = "temperature_high"
    TEMPERATURE_LOW = "temperature_low"
    HUMIDITY_HIGH = "humidity_high"
    HUMIDITY_LOW = "humidity_low"
    SOIL_MOISTURE_LOW = "soil_moisture_low"
    SOIL_PH_ABNORMAL = "soil_ph_abnormal"
    DEVICE_OFFLINE = "device_offline"
    DEVICE_FAULT = "device_fault"
    POWER_LOW = "power_low"
    CUSTOM = "custom"


class Alert(Base):
    """Alert model for system notifications"""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)

    # Alert classification
    alert_type = Column(Enum(AlertType), nullable=False)
    alert_level = Column(Enum(AlertLevel), default=AlertLevel.WARNING, nullable=False)
    status = Column(Enum(AlertStatus), default=AlertStatus.ACTIVE, nullable=False)

    # Source
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="SET NULL"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="SET NULL"), nullable=True)

    # Trigger values
    trigger_value = Column(Float, nullable=True)  # 触发值
    threshold_value = Column(Float, nullable=True)  # 阈值

    # Owner
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Timestamps
    triggered_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)

    # Additional info
    notes = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", back_populates="alerts")

    def __repr__(self):
        return f"<Alert(id={self.id}, title='{self.title}', level='{self.alert_level}', status='{self.status}')>"


class AlertThreshold(Base):
    """Alert threshold configuration model"""
    __tablename__ = "alert_thresholds"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)

    # Scope
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False)

    # Threshold type
    alert_type = Column(Enum(AlertType), nullable=False)

    # Threshold values
    min_value = Column(Float, nullable=True)
    max_value = Column(Float, nullable=True)
    unit = Column(String(20), nullable=True)

    # Notification settings
    notify_email = Column(Integer, default=1)
    notify_sms = Column(Integer, default=0)
    notify_wechat = Column(Integer, default=0)

    # Status
    is_active = Column(Integer, default=1, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    farm = relationship("Farm", back_populates="alert_thresholds")

    def __repr__(self):
        return f"<AlertThreshold(id={self.id}, name='{self.name}', type='{self.alert_type}')>"
