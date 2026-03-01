"""
Sensor data simulator for development and testing
This module simulates sensor data generation when real sensors are not available.
"""
import asyncio
import random
from datetime import datetime
from typing import Optional
import logging

from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.device import Device, DeviceStatus, DeviceType
from app.models.sensor_data import SensorData
from app.models.farm import Farm

logger = logging.getLogger(__name__)

# Simulation state
_simulation_task: Optional[asyncio.Task] = None
_running = False


def generate_sensor_value(device_type: DeviceType, base_value: Optional[float] = None) -> Optional[float]:
    """Generate simulated sensor value based on device type"""
    # Value ranges for different sensor types
    ranges = {
        DeviceType.TEMPERATURE: (15, 35),      # Celsius
        DeviceType.HUMIDITY: (30, 90),         # Percentage
        DeviceType.SOIL_MOISTURE: (20, 80),    # Percentage
        DeviceType.SOIL_PH: (5.5, 7.5),        # pH value
        DeviceType.LIGHT: (1000, 100000),      # Lux
        DeviceType.CO2: (300, 2000),           # PPM
        DeviceType.WIND_SPEED: (0, 15),        # m/s
        DeviceType.RAINFALL: (0, 50),          # mm
    }

    if device_type not in ranges:
        return None

    min_val, max_val = ranges[device_type]

    if base_value is not None:
        # Add small variation to base value
        variation = (max_val - min_val) * 0.1
        value = base_value + random.uniform(-variation, variation)
        value = max(min_val, min(max_val, value))
    else:
        value = random.uniform(min_val, max_val)

    return round(value, 2)


async def simulate_sensor_data():
    """Generate and store simulated sensor data for all active sensors"""
    async with AsyncSessionLocal() as db:
        try:
            # Get all active sensor devices
            result = await db.execute(
                select(Device)
                .where(Device.is_active == True)
                .where(Device.status == DeviceStatus.ONLINE)
            )
            devices = result.scalars().all()

            if not devices:
                logger.debug("No active sensor devices found for simulation")
                return

            for device in devices:
                # Only simulate for sensor types
                sensor_types = [
                    DeviceType.TEMPERATURE, DeviceType.HUMIDITY,
                    DeviceType.SOIL_MOISTURE, DeviceType.SOIL_PH,
                    DeviceType.LIGHT, DeviceType.CO2,
                    DeviceType.WIND_SPEED, DeviceType.RAINFALL
                ]

                if device.device_type not in sensor_types:
                    continue

                # Create sensor data record
                sensor_data = SensorData(
                    device_id=device.id,
                    farm_id=device.farm_id,
                    recorded_at=datetime.utcnow()
                )

                # Generate values based on device type
                # We'll generate all values for combined display, but focus on the primary metric
                sensor_data.temperature = generate_sensor_value(DeviceType.TEMPERATURE)
                sensor_data.humidity = generate_sensor_value(DeviceType.HUMIDITY)
                sensor_data.soil_moisture = generate_sensor_value(DeviceType.SOIL_MOISTURE)
                sensor_data.soil_ph = generate_sensor_value(DeviceType.SOIL_PH)
                sensor_data.light_intensity = generate_sensor_value(DeviceType.LIGHT)
                sensor_data.co2 = generate_sensor_value(DeviceType.CO2)
                sensor_data.wind_speed = generate_sensor_value(DeviceType.WIND_SPEED)
                sensor_data.rainfall = generate_sensor_value(DeviceType.RAINFALL)

                # Battery and signal simulation
                sensor_data.battery_level = random.uniform(60, 100)
                sensor_data.signal_strength = random.randint(-80, -30)

                db.add(sensor_data)

                # Update device last seen
                device.last_seen = datetime.utcnow()

            await db.commit()
            logger.info(f"Generated simulated data for {len(devices)} devices")

        except Exception as e:
            logger.error(f"Error in sensor simulation: {e}")
            await db.rollback()


async def simulation_loop():
    """Main simulation loop"""
    global _running

    logger.info("Starting sensor data simulation...")
    _running = True

    while _running:
        try:
            await simulate_sensor_data()
        except Exception as e:
            logger.error(f"Error in simulation loop: {e}")

        await asyncio.sleep(settings.SENSOR_DATA_INTERVAL)


def start_simulation():
    """Start the sensor simulation task"""
    global _simulation_task

    if _simulation_task is not None and not _simulation_task.done():
        logger.warning("Simulation already running")
        return

    _simulation_task = asyncio.create_task(simulation_loop())
    logger.info("Sensor simulation started")


def stop_simulation():
    """Stop the sensor simulation task"""
    global _running, _simulation_task

    _running = False

    if _simulation_task is not None:
        _simulation_task.cancel()
        _simulation_task = None

    logger.info("Sensor simulation stopped")


# Sensor interface for real sensors (to be implemented)
class SensorInterface:
    """Base class for sensor interfaces - to be extended for real sensors"""

    def __init__(self, device_id: int, config: dict = None):
        self.device_id = device_id
        self.config = config or {}

    async def connect(self) -> bool:
        """Connect to the sensor"""
        raise NotImplementedError

    async def disconnect(self):
        """Disconnect from the sensor"""
        raise NotImplementedError

    async def read_data(self) -> dict:
        """Read data from the sensor"""
        raise NotImplementedError

    async def write_data(self, data: dict) -> bool:
        """Write data to the sensor (for controllers)"""
        raise NotImplementedError
