"""
Sensors module for real and simulated sensor interfaces
"""
from app.sensors.simulator import (
    start_simulation,
    stop_simulation,
    SensorInterface,
    generate_sensor_value
)

__all__ = [
    "start_simulation",
    "stop_simulation",
    "SensorInterface",
    "generate_sensor_value",
]
