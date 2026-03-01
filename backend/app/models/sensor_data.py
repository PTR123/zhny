"""
Sensor data model for time-series data storage (TimescaleDB)
"""
from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base


class SensorData(Base):
    """Sensor data model for time-series storage"""
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)

    # Timestamp (primary time dimension for TimescaleDB)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Sensor values
    temperature = Column(Float, nullable=True)       # Temperature in Celsius
    humidity = Column(Float, nullable=True)          # Humidity in percentage
    soil_moisture = Column(Float, nullable=True)     # Soil moisture in percentage
    soil_ph = Column(Float, nullable=True)           # Soil pH value
    light_intensity = Column(Float, nullable=True)   # Light intensity in lux
    co2 = Column(Float, nullable=True)               # CO2 concentration in ppm
    wind_speed = Column(Float, nullable=True)        # Wind speed in m/s
    rainfall = Column(Float, nullable=True)          # Rainfall in mm

    # Additional data
    battery_level = Column(Float, nullable=True)     # Battery level percentage
    signal_strength = Column(Integer, nullable=True) # Signal strength dBm

    # Relationships
    device = relationship("Device", back_populates="sensor_data")

    # Composite indexes for efficient queries
    __table_args__ = (
        Index('ix_sensor_data_device_time', 'device_id', 'recorded_at'),
        Index('ix_sensor_data_farm_time', 'farm_id', 'recorded_at'),
    )

    def __repr__(self):
        return f"<SensorData(id={self.id}, device_id={self.device_id}, recorded_at='{self.recorded_at}')>"
