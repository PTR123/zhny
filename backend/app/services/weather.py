"""
Weather Service - Mock implementation with reserved API interface
天气服务 - 模拟实现，预留真实API接口
"""
import random
from datetime import datetime, timedelta
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class WeatherData:
    """Current weather data"""
    temperature: float          # 摄氏度
    humidity: float             # 百分比
    wind_speed: float           # m/s
    wind_direction: str         # 风向
    rainfall: float             # mm
    weather_condition: str      # sunny, cloudy, rainy, etc.
    visibility: float           # km
    pressure: float             # hPa


@dataclass
class WeatherForecast:
    """Weather forecast for a single day"""
    date: datetime
    temperature_high: float
    temperature_low: float
    humidity: float
    rainfall_probability: float  # 0-100
    weather_condition: str
    wind_speed: float


class WeatherService:
    """
    天气数据服务
    当前使用模拟数据，预留接口可接入真实天气API（如和风天气）
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self._cache: dict = {}

    async def get_current_weather(
        self,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> WeatherData:
        """
        获取当前天气数据
        TODO: 接入真实天气API时替换此实现
        """
        # 模拟数据 - 基于季节和时间的变化
        now = datetime.now()
        month = now.month
        hour = now.hour

        # 根据月份模拟季节性温度变化
        if month in [3, 4, 5]:  # 春季
            base_temp = random.uniform(15, 25)
        elif month in [6, 7, 8]:  # 夏季
            base_temp = random.uniform(25, 35)
        elif month in [9, 10, 11]:  # 秋季
            base_temp = random.uniform(10, 22)
        else:  # 冬季
            base_temp = random.uniform(-5, 10)

        # 根据时间模拟日变化
        if 6 <= hour <= 18:
            temp_adjustment = random.uniform(2, 5)
        else:
            temp_adjustment = random.uniform(-5, -2)

        temperature = round(base_temp + temp_adjustment, 1)
        humidity = round(random.uniform(40, 85), 1)
        wind_speed = round(random.uniform(0, 8), 1)
        rainfall = round(random.uniform(0, 5) if random.random() > 0.7 else 0, 1)

        conditions = ["sunny", "cloudy", "overcast", "light_rain", "rainy"]
        weather_condition = random.choice(conditions)

        return WeatherData(
            temperature=temperature,
            humidity=humidity,
            wind_speed=wind_speed,
            wind_direction=random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
            rainfall=rainfall,
            weather_condition=weather_condition,
            visibility=round(random.uniform(5, 20), 1),
            pressure=round(random.uniform(1000, 1025), 1)
        )

    async def get_forecast(
        self,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        days: int = 7
    ) -> List[WeatherForecast]:
        """
        获取未来N天天气预报
        TODO: 接入真实天气API时替换此实现
        """
        forecasts = []
        now = datetime.now()

        for i in range(days):
            date = now + timedelta(days=i)
            month = date.month

            # 根据季节模拟温度范围
            if month in [3, 4, 5]:
                temp_high = random.uniform(18, 28)
                temp_low = random.uniform(8, 16)
            elif month in [6, 7, 8]:
                temp_high = random.uniform(28, 38)
                temp_low = random.uniform(20, 26)
            elif month in [9, 10, 11]:
                temp_high = random.uniform(14, 24)
                temp_low = random.uniform(6, 14)
            else:
                temp_high = random.uniform(0, 10)
                temp_low = random.uniform(-8, 2)

            conditions = ["sunny", "cloudy", "overcast", "light_rain", "rainy"]
            weather_condition = random.choice(conditions)

            # 根据天气状况调整降雨概率
            if weather_condition in ["light_rain", "rainy"]:
                rainfall_prob = random.uniform(60, 90)
            elif weather_condition == "overcast":
                rainfall_prob = random.uniform(30, 50)
            else:
                rainfall_prob = random.uniform(0, 20)

            forecast = WeatherForecast(
                date=date,
                temperature_high=round(temp_high, 1),
                temperature_low=round(temp_low, 1),
                humidity=round(random.uniform(40, 85), 1),
                rainfall_probability=round(rainfall_prob, 1),
                weather_condition=weather_condition,
                wind_speed=round(random.uniform(0, 10), 1)
            )
            forecasts.append(forecast)

        return forecasts

    async def will_rain_next_days(
        self,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        days: int = 3
    ) -> bool:
        """检查未来几天是否会下雨"""
        forecasts = await self.get_forecast(latitude, longitude, days)
        return any(f.rainfall_probability > 50 for f in forecasts)


# 全局实例
weather_service = WeatherService()
