"""
Device model for managing IoT devices
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum, Boolean
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class DeviceType(str, enum.Enum):
    """Device type enumeration"""
    # Sensors
    TEMPERATURE = "temperature"      # 温度传感器
    HUMIDITY = "humidity"            # 湿度传感器
    SOIL_MOISTURE = "soil_moisture"  # 土壤湿度
    SOIL_PH = "soil_ph"              # 土壤PH
    LIGHT = "light"                  # 光照传感器
    CO2 = "co2"                      # CO2传感器
    WIND_SPEED = "wind_speed"        # 风速传感器
    RAINFALL = "rainfall"            # 雨量传感器

    # Controllers
    IRRIGATION = "irrigation"        # 灌溉设备
    VENTILATION = "ventilation"      # 通风设备
    LIGHTING = "lighting"            # 补光设备
    HEATING = "heating"              # 加温设备
    COOLING = "cooling"              # 降温设备
    FERTILIZATION = "fertilization"  # 施肥设备


class DeviceStatus(str, enum.Enum):
    """Device status enumeration"""
    ONLINE = "online"
    OFFLINE = "offline"
    FAULT = "fault"
    MAINTENANCE = "maintenance"


class DeviceMode(str, enum.Enum):
    """Device control mode"""
    MANUAL = "manual"      # 手动模式
    AUTO = "auto"          # 自动模式
    SCHEDULED = "scheduled"  # 定时模式


class Device(Base):
    """Device model for sensors and controllers"""
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)

    # Device info
    device_type = Column(Enum(DeviceType), nullable=False)
    device_sn = Column(String(100), unique=True, nullable=False)  # Serial number
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)

    # Location
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False)
    location = Column(String(255), nullable=True)  # Location description
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Status and control
    status = Column(Enum(DeviceStatus), default=DeviceStatus.OFFLINE, nullable=False)
    mode = Column(Enum(DeviceMode), default=DeviceMode.MANUAL, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Control values (for controllers)
    current_value = Column(Float, nullable=True)  # Current setting value
    min_value = Column(Float, nullable=True)      # Minimum allowed value
    max_value = Column(Float, nullable=True)      # Maximum allowed value
    unit = Column(String(20), nullable=True)      # Unit of measurement

    # Last communication
    last_seen = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    farm = relationship("Farm", back_populates="devices")
    sensor_data = relationship("SensorData", back_populates="device", cascade="all, delete-orphan")
    ai_decisions = relationship("AIDecision", back_populates="device")

    def __repr__(self):
        return f"<Device(id={self.id}, name='{self.name}', type='{self.device_type}', status='{self.status}')>"
