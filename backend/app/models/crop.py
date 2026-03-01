"""
Crop model for managing crop information
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class CropStatus(str, enum.Enum):
    """Crop status enumeration"""
    PLANNED = "planned"          # 计划中
    PLANTED = "planted"          # 已种植
    GROWING = "growing"          # 生长中
    FLOWERING = "flowering"      # 开花期
    FRUITING = "fruiting"        # 结果期
    HARVESTING = "harvesting"    # 收获期
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 失败


class CropCategory(str, enum.Enum):
    """Crop category enumeration"""
    VEGETABLE = "vegetable"      # 蔬菜
    FRUIT = "fruit"              # 水果
    GRAIN = "grain"              # 谷物
    LEGUME = "legume"            # 豆类
    ROOT = "root"                # 根茎类
    OTHER = "other"              # 其他


class Crop(Base):
    """Crop model for tracking crop growth and production"""
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    variety = Column(String(100), nullable=True)  # 品种
    category = Column(Enum(CropCategory), default=CropCategory.VEGETABLE, nullable=False)

    # Location
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False)
    plot_number = Column(String(50), nullable=True)  # 地块编号
    planting_area = Column(Float, nullable=True)     # 种植面积(平方米)

    # Dates
    planting_date = Column(Date, nullable=True)
    expected_harvest_date = Column(Date, nullable=True)
    actual_harvest_date = Column(Date, nullable=True)

    # Growth info
    status = Column(Enum(CropStatus), default=CropStatus.PLANNED, nullable=False)
    growth_stage = Column(String(50), nullable=True)  # 生长阶段
    growth_days = Column(Integer, default=0)          # 生长天数

    # Quantity
    expected_yield = Column(Float, nullable=True)  # 预期产量(kg)
    actual_yield = Column(Float, nullable=True)    # 实际产量(kg)

    # Owner
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Notes
    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    farm = relationship("Farm", back_populates="crops")
    user = relationship("User", back_populates="crops")
    ai_decisions = relationship("AIDecision", back_populates="crop")

    def __repr__(self):
        return f"<Crop(id={self.id}, name='{self.name}', status='{self.status}')>"
