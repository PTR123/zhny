"""
Farm model for managing farm areas
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class FarmType(str, enum.Enum):
    """Farm type enumeration"""
    GREENHOUSE = "greenhouse"  # 温室
    OPEN_FIELD = "open_field"  # 露天
    ORCHARD = "orchard"        # 果园
    LIVESTOCK = "livestock"    # 畜牧


class Farm(Base):
    """Farm/Agricultural area model"""
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    farm_type = Column(Enum(FarmType), default=FarmType.OPEN_FIELD, nullable=False)

    # Location
    address = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    area = Column(Float, nullable=True)  # Area in square meters

    # Owner
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Status
    is_active = Column(Integer, default=1, nullable=False)  # 1=active, 0=inactive

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    owner = relationship("User", back_populates="farms")
    devices = relationship("Device", back_populates="farm", cascade="all, delete-orphan")
    crops = relationship("Crop", back_populates="farm", cascade="all, delete-orphan")
    alert_thresholds = relationship("AlertThreshold", back_populates="farm", cascade="all, delete-orphan")
    ai_decisions = relationship("AIDecision", back_populates="farm", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Farm(id={self.id}, name='{self.name}', code='{self.code}')>"
