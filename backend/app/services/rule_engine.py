"""
AI Rule Engine - Core decision logic
AI决策规则引擎 - 核心决策逻辑
"""
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.ai_decision import AIDecision, DecisionType, DecisionStatus
from app.models.crop import Crop, CropStatus
from app.models.device import Device, DeviceType
from app.models.sensor_data import SensorData
from app.models.farm import Farm
from app.services.weather import weather_service


@dataclass
class SensorSnapshot:
    """Snapshot of current sensor readings"""
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    soil_ph: Optional[float] = None
    light_intensity: Optional[float] = None
    co2: Optional[float] = None
    wind_speed: Optional[float] = None
    rainfall: Optional[float] = None


@dataclass
class DecisionResult:
    """Result of a decision evaluation"""
    should_create: bool
    decision_type: DecisionType
    title: str
    description: str
    recommendation: str
    action_params: Optional[Dict[str, Any]] = None
    confidence: float = 0.8
    priority: int = 3
    valid_until: Optional[datetime] = None


class RuleEngine:
    """
    AI决策规则引擎
    基于传感器数据、作物状态、天气等输入生成智能决策
    """

    # 作物平均产量基准 (kg/m²)
    CROP_YIELD_BASELINE = {
        "vegetable": 3.0,  # 蔬菜
        "fruit": 5.0,      # 水果
        "grain": 0.5,      # 谷物
        "legume": 1.5,     # 豆类
        "root": 4.0,       # 根茎类
        "other": 2.0,      # 其他
    }

    # 作物生长周期基准 (天)
    CROP_GROWTH_DAYS = {
        "vegetable": 60,
        "fruit": 120,
        "grain": 90,
        "legume": 70,
        "root": 80,
        "other": 60,
    }

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_latest_sensor_data(self, farm_id: int) -> SensorSnapshot:
        """获取农场最新的传感器数据"""
        result = await self.db.execute(
            select(SensorData)
            .where(SensorData.farm_id == farm_id)
            .order_by(SensorData.recorded_at.desc())
            .limit(1)
        )
        sensor = result.scalar_one_or_none()

        if not sensor:
            return SensorSnapshot()

        return SensorSnapshot(
            temperature=sensor.temperature,
            humidity=sensor.humidity,
            soil_moisture=sensor.soil_moisture,
            soil_ph=sensor.soil_ph,
            light_intensity=sensor.light_intensity,
            co2=sensor.co2,
            wind_speed=sensor.wind_speed,
            rainfall=sensor.rainfall,
        )

    async def get_farm_crops(self, farm_id: int) -> List[Crop]:
        """获取农场的活跃作物"""
        result = await self.db.execute(
            select(Crop).where(
                Crop.farm_id == farm_id,
                Crop.status.in_([
                    CropStatus.PLANTED,
                    CropStatus.GROWING,
                    CropStatus.FLOWERING,
                    CropStatus.FRUITING
                ])
            )
        )
        return list(result.scalars().all())

    async def get_irrigation_devices(self, farm_id: int) -> List[Device]:
        """获取农场的灌溉设备"""
        result = await self.db.execute(
            select(Device).where(
                Device.farm_id == farm_id,
                Device.device_type == DeviceType.IRRIGATION,
                Device.is_active == True
            )
        )
        return list(result.scalars().all())

    # ==================== 灌溉决策规则 ====================

    async def evaluate_irrigation(
        self,
        farm: Farm,
        sensor_data: SensorSnapshot,
        weather_data: Optional[Dict] = None
    ) -> Optional[DecisionResult]:
        """
        灌溉决策规则:
        - 土壤湿度 < 25%: 紧急灌溉
        - 土壤湿度 25-35% + 无雨预报: 建议灌溉
        - 土壤湿度 35-45% + 高温(>30°C): 建议灌溉补充
        - 土壤湿度 45-60%: 观察
        - 土壤湿度 > 60%: 无需灌溉
        """
        if sensor_data.soil_moisture is None:
            return None

        soil_moisture = sensor_data.soil_moisture
        temperature = sensor_data.temperature or 25.0

        # 获取灌溉设备
        irrigation_devices = await self.get_irrigation_devices(farm.id)
        has_irrigation = len(irrigation_devices) > 0

        # 检查天气预报
        will_rain = await weather_service.will_rain_next_days(
            farm.latitude, farm.longitude, days=2
        ) if farm.latitude and farm.longitude else False

        # 决策规则
        if soil_moisture < 25:
            water_amount = round((60 - soil_moisture) * 0.5 * (farm.area or 100), 1)
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.IRRIGATION,
                title="紧急灌溉建议",
                description=f"土壤湿度过低({soil_moisture}%)，作物处于缺水状态，需要立即灌溉",
                recommendation=f"建议立即进行灌溉，预计需水量约{water_amount}升",
                action_params={
                    "water_amount_liters": water_amount,
                    "irrigation_duration_minutes": int(water_amount / 10),
                    "device_ids": [d.id for d in irrigation_devices] if irrigation_devices else []
                },
                confidence=0.95,
                priority=5,
                valid_until=datetime.utcnow() + timedelta(hours=6)
            )

        elif soil_moisture < 35 and not will_rain:
            water_amount = round((50 - soil_moisture) * 0.4 * (farm.area or 100), 1)
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.IRRIGATION,
                title="灌溉建议",
                description=f"土壤湿度偏低({soil_moisture}%)，且未来2天无降雨预报",
                recommendation=f"建议今日进行灌溉，预计需水量约{water_amount}升",
                action_params={
                    "water_amount_liters": water_amount,
                    "irrigation_duration_minutes": int(water_amount / 10),
                    "device_ids": [d.id for d in irrigation_devices] if irrigation_devices else []
                },
                confidence=0.85,
                priority=4,
                valid_until=datetime.utcnow() + timedelta(hours=24)
            )

        elif soil_moisture < 45 and temperature > 30:
            water_amount = round((50 - soil_moisture) * 0.3 * (farm.area or 100), 1)
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.IRRIGATION,
                title="补充灌溉建议",
                description=f"气温较高({temperature}°C)，土壤湿度({soil_moisture}%)偏低，建议适当补充灌溉",
                recommendation=f"建议在早晨或傍晚进行补充灌溉，预计需水量约{water_amount}升",
                action_params={
                    "water_amount_liters": water_amount,
                    "irrigation_duration_minutes": int(water_amount / 15),
                    "device_ids": [d.id for d in irrigation_devices] if irrigation_devices else []
                },
                confidence=0.75,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(hours=12)
            )

        elif soil_moisture > 60 and has_irrigation:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.IRRIGATION,
                title="无需灌溉",
                description=f"土壤湿度充足({soil_moisture}%)，无需额外灌溉",
                recommendation="当前土壤湿度适宜，建议暂停灌溉设备，避免过度浇水",
                action_params={
                    "action": "pause_irrigation"
                },
                confidence=0.9,
                priority=1,
                valid_until=datetime.utcnow() + timedelta(hours=24)
            )

        return None

    # ==================== 施肥建议规则 ====================

    async def evaluate_fertilization(
        self,
        farm: Farm,
        crop: Optional[Crop],
        sensor_data: SensorSnapshot
    ) -> Optional[DecisionResult]:
        """
        施肥建议规则:
        - 根据作物生长阶段和土壤pH值推荐
        """
        if not crop:
            return None

        soil_ph = sensor_data.soil_ph or 6.5
        growth_stage = crop.growth_stage or ""
        growth_days = crop.growth_days or 0

        fertilizer_amount = round((crop.planting_area or 100) * 0.02, 1)

        # 幼苗期
        if crop.status == CropStatus.PLANTED or "幼苗" in growth_stage:
            if soil_ph < 6.0:
                return DecisionResult(
                    should_create=True,
                    decision_type=DecisionType.FERTILIZATION,
                    title="氮肥施用建议",
                    description=f"作物{crop.name}处于幼苗期，土壤pH值偏低({soil_ph})",
                    recommendation=f"建议施用氮肥促进幼苗生长，用量约{fertilizer_amount}kg，同时可施用石灰调节pH",
                    action_params={
                        "fertilizer_type": "氮肥",
                        "amount_kg": fertilizer_amount,
                        "lime_amount_kg": round(fertilizer_amount * 0.5, 1)
                    },
                    confidence=0.8,
                    priority=3,
                    valid_until=datetime.utcnow() + timedelta(days=3)
                )
            else:
                return DecisionResult(
                    should_create=True,
                    decision_type=DecisionType.FERTILIZATION,
                    title="幼苗期施肥建议",
                    description=f"作物{crop.name}处于幼苗期，土壤pH正常({soil_ph})",
                    recommendation=f"建议进行常规施肥，以氮肥为主，用量约{fertilizer_amount}kg",
                    action_params={
                        "fertilizer_type": "氮肥",
                        "amount_kg": fertilizer_amount
                    },
                    confidence=0.75,
                    priority=2,
                    valid_until=datetime.utcnow() + timedelta(days=5)
                )

        # 生长期
        elif crop.status == CropStatus.GROWING:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.FERTILIZATION,
                title="追肥建议",
                description=f"作物{crop.name}处于生长旺盛期",
                recommendation=f"建议追施复合肥(NPK)，促进全面生长，用量约{fertilizer_amount * 1.5}kg",
                action_params={
                    "fertilizer_type": "复合肥NPK",
                    "amount_kg": round(fertilizer_amount * 1.5, 1)
                },
                confidence=0.8,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(days=7)
            )

        # 开花期
        elif crop.status == CropStatus.FLOWERING:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.FERTILIZATION,
                title="花期施肥建议",
                description=f"作物{crop.name}处于开花期",
                recommendation=f"建议增施磷钾肥，促进花果发育，用量约{fertilizer_amount}kg",
                action_params={
                    "fertilizer_type": "磷钾肥",
                    "amount_kg": fertilizer_amount
                },
                confidence=0.85,
                priority=4,
                valid_until=datetime.utcnow() + timedelta(days=5)
            )

        # 结果期
        elif crop.status == CropStatus.FRUITING:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.FERTILIZATION,
                title="结果期施肥建议",
                description=f"作物{crop.name}处于结果期",
                recommendation=f"建议追施钾肥，提高果实品质，用量约{fertilizer_amount * 0.8}kg",
                action_params={
                    "fertilizer_type": "钾肥",
                    "amount_kg": round(fertilizer_amount * 0.8, 1)
                },
                confidence=0.8,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(days=5)
            )

        return None

    # ==================== 病虫害预警规则 ====================

    async def evaluate_pest_risk(
        self,
        farm: Farm,
        sensor_data: SensorSnapshot
    ) -> Optional[DecisionResult]:
        """
        病虫害风险评估:
        - 高温高湿(>28°C, >80%): 真菌病害风险
        - 干燥高温(>30°C, <40%): 螨虫、蚜虫风险
        - 适温高湿(20-25°C, >70%): 细菌性病害风险
        """
        temperature = sensor_data.temperature
        humidity = sensor_data.humidity

        if temperature is None or humidity is None:
            return None

        # 高温高湿 - 真菌病害风险
        if temperature > 28 and humidity > 80:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.PEST_CONTROL,
                title="真菌病害预警",
                description=f"当前环境高温高湿(温度{temperature}°C，湿度{humidity}%)，易发真菌病害",
                recommendation="建议加强通风，喷洒预防性杀菌剂（如多菌灵、代森锰锌），注意检查霜霉病、白粉病等",
                action_params={
                    "risk_type": "真菌病害",
                    "pesticides": ["多菌灵", "代森锰锌"],
                    "ventilation_needed": True
                },
                confidence=0.85,
                priority=4,
                valid_until=datetime.utcnow() + timedelta(days=2)
            )

        # 干燥高温 - 螨虫蚜虫风险
        if temperature > 30 and humidity < 40:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.PEST_CONTROL,
                title="虫害预警",
                description=f"当前环境干燥高温(温度{temperature}°C，湿度{humidity}%)，易发螨虫、蚜虫",
                recommendation="建议喷洒杀虫剂（如阿维菌素、吡虫啉），适当增加湿度，检查叶背是否有虫卵",
                action_params={
                    "risk_type": "虫害",
                    "pesticides": ["阿维菌素", "吡虫啉"],
                    "humidity_increase": True
                },
                confidence=0.8,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(days=3)
            )

        # 适温高湿 - 细菌性病害
        if 20 <= temperature <= 25 and humidity > 70:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.PEST_CONTROL,
                title="细菌性病害预警",
                description=f"当前环境适温高湿(温度{temperature}°C，湿度{humidity}%)，易发细菌性病害",
                recommendation="建议喷洒农用链霉素或铜制剂预防，注意排水，避免积水",
                action_params={
                    "risk_type": "细菌性病害",
                    "pesticides": ["农用链霉素", "波尔多液"],
                    "drainage_check": True
                },
                confidence=0.75,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(days=3)
            )

        return None

    # ==================== 采收时机规则 ====================

    async def evaluate_harvest(self, crop: Crop) -> Optional[DecisionResult]:
        """
        采收时机评估:
        - 生长天数接近预期 + 结果期: 建议近期采收
        - 生长天数达到预期: 建议立即采收
        """
        if not crop:
            return None

        if crop.status not in [CropStatus.FRUITING, CropStatus.HARVESTING]:
            return None

        growth_days = crop.growth_days or 0
        category = crop.category.value if crop.category else "other"
        expected_days = self.CROP_GROWTH_DAYS.get(category, 60)

        if crop.expected_harvest_date:
            days_to_harvest = (crop.expected_harvest_date - date.today()).days
        else:
            days_to_harvest = expected_days - growth_days

        # 已到或超过预期采收期
        if days_to_harvest <= 0:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.HARVEST,
                title="采收建议",
                description=f"作物{crop.name}已达到预期采收期",
                recommendation=f"建议立即安排采收，预计产量约{crop.expected_yield or '未知'}kg",
                action_params={
                    "crop_id": crop.id,
                    "expected_yield_kg": crop.expected_yield
                },
                confidence=0.9,
                priority=5,
                valid_until=datetime.utcnow() + timedelta(days=3)
            )

        # 接近采收期 (7天内)
        elif days_to_harvest <= 7:
            return DecisionResult(
                should_create=True,
                decision_type=DecisionType.HARVEST,
                title="采收准备提醒",
                description=f"作物{crop.name}预计{days_to_harvest}天后可采收",
                recommendation=f"建议提前准备采收工具和储存设施，采收前一周停止施肥",
                action_params={
                    "crop_id": crop.id,
                    "days_to_harvest": days_to_harvest
                },
                confidence=0.85,
                priority=3,
                valid_until=datetime.utcnow() + timedelta(days=7)
            )

        return None

    # ==================== 产量预测规则 ====================

    async def predict_yield(
        self,
        crop: Crop,
        sensor_data: SensorSnapshot
    ) -> Optional[DecisionResult]:
        """
        产量预测:
        预测产量 = 基准产量 × 生长系数 × 环境系数
        """
        if not crop:
            return None

        if crop.status in [CropStatus.PLANNED, CropStatus.COMPLETED, CropStatus.FAILED]:
            return None

        category = crop.category.value if crop.category else "other"
        planting_area = crop.planting_area or 100
        growth_days = crop.growth_days or 0
        expected_days = self.CROP_GROWTH_DAYS.get(category, 60)

        # 基准产量 = 作物品种平均产量 × 种植面积
        baseline_yield = self.CROP_YIELD_BASELINE.get(category, 2.0) * planting_area

        # 生长系数 = 实际生长天数 / 预期生长天数 (max 1.0)
        growth_factor = min(growth_days / expected_days, 1.0) if expected_days > 0 else 0.5

        # 环境系数 = 基于传感器数据计算的适宜度 (0.7-1.1)
        environment_factor = 1.0
        if sensor_data.soil_moisture is not None:
            if 40 <= sensor_data.soil_moisture <= 70:
                environment_factor += 0.05
            elif sensor_data.soil_moisture < 30:
                environment_factor -= 0.15
            elif sensor_data.soil_moisture > 80:
                environment_factor -= 0.05

        if sensor_data.temperature is not None:
            if 20 <= sensor_data.temperature <= 30:
                environment_factor += 0.05
            elif sensor_data.temperature < 10 or sensor_data.temperature > 35:
                environment_factor -= 0.1

        environment_factor = max(0.7, min(1.1, environment_factor))

        # 预测产量
        predicted_yield = round(baseline_yield * growth_factor * environment_factor, 1)

        return DecisionResult(
            should_create=True,
            decision_type=DecisionType.YIELD_PREDICTION,
            title=f"{crop.name}产量预测",
            description=f"基于当前生长状态(生长{growth_days}天)和环境条件预测",
            recommendation=f"预计产量约{predicted_yield}kg，" + (
                f"高于预期" if predicted_yield > (crop.expected_yield or 0) else
                f"接近预期" if abs(predicted_yield - (crop.expected_yield or 0)) < predicted_yield * 0.2 else
                f"建议加强管理以提高产量"
            ),
            action_params={
                "predicted_yield_kg": predicted_yield,
                "baseline_yield_kg": round(baseline_yield, 1),
                "growth_factor": round(growth_factor, 2),
                "environment_factor": round(environment_factor, 2)
            },
            confidence=0.7 + growth_factor * 0.15,
            priority=2,
            valid_until=datetime.utcnow() + timedelta(days=7)
        )

    # ==================== 种植建议规则 ====================

    async def evaluate_planting(
        self,
        farm: Farm,
        sensor_data: SensorSnapshot
    ) -> Optional[DecisionResult]:
        """
        种植建议:
        - 根据当前环境条件推荐适合的作物
        """
        temperature = sensor_data.temperature or 25
        humidity = sensor_data.humidity or 60
        soil_ph = sensor_data.soil_ph or 6.5
        light = sensor_data.light_intensity or 50000

        recommendations = []

        # 温带蔬菜 (15-25°C)
        if 15 <= temperature <= 25:
            recommendations.append("叶菜类(生菜、菠菜、白菜)")
            recommendations.append("豆类(豌豆、四季豆)")

        # 喜温蔬菜 (20-30°C)
        if 20 <= temperature <= 30:
            recommendations.append("茄果类(番茄、茄子、辣椒)")
            recommendations.append("瓜类(黄瓜、南瓜)")

        # 热带作物 (>25°C)
        if temperature > 25:
            recommendations.append("热带水果")

        # 土壤pH建议
        ph_advice = ""
        if soil_ph < 5.5:
            ph_advice = "土壤偏酸，建议种植蓝莓、茶树等喜酸作物，或施用石灰调节"
        elif soil_ph > 7.5:
            ph_advice = "土壤偏碱，建议种植菠菜、甜菜等耐碱作物"
        else:
            ph_advice = "土壤pH适中，适合大多数作物生长"

        if not recommendations:
            return None

        return DecisionResult(
            should_create=True,
            decision_type=DecisionType.PLANTING,
            title="种植建议",
            description=f"基于当前环境(温度{temperature}°C，湿度{humidity}%，pH{soil_ph})的种植推荐",
            recommendation=f"推荐作物：{', '.join(recommendations[:3])}。{ph_advice}",
            action_params={
                "recommended_crops": recommendations[:5],
                "soil_ph": soil_ph,
                "temperature": temperature
            },
            confidence=0.7,
            priority=2,
            valid_until=datetime.utcnow() + timedelta(days=14)
        )

    # ==================== 综合决策生成 ====================

    async def generate_decisions(
        self,
        farm: Farm,
        decision_types: Optional[List[DecisionType]] = None
    ) -> List[DecisionResult]:
        """
        为指定农场生成所有类型的决策
        """
        results = []

        # 获取传感器数据
        sensor_data = await self.get_latest_sensor_data(farm.id)

        # 获取天气数据
        weather = await weather_service.get_current_weather(farm.latitude, farm.longitude)
        weather_dict = {
            "temperature": weather.temperature,
            "humidity": weather.humidity,
            "condition": weather.weather_condition,
            "rainfall": weather.rainfall
        }

        # 获取作物
        crops = await self.get_farm_crops(farm.id)
        primary_crop = crops[0] if crops else None

        # 默认生成所有类型
        if not decision_types:
            decision_types = list(DecisionType)

        # 灌溉决策
        if DecisionType.IRRIGATION in decision_types:
            result = await self.evaluate_irrigation(farm, sensor_data, weather_dict)
            if result:
                results.append(result)

        # 施肥建议 (针对主要作物)
        if DecisionType.FERTILIZATION in decision_types and primary_crop:
            result = await self.evaluate_fertilization(farm, primary_crop, sensor_data)
            if result:
                results.append(result)

        # 病虫害预警
        if DecisionType.PEST_CONTROL in decision_types:
            result = await self.evaluate_pest_risk(farm, sensor_data)
            if result:
                results.append(result)

        # 采收时机 (针对每个作物)
        if DecisionType.HARVEST in decision_types:
            for crop in crops:
                result = await self.evaluate_harvest(crop)
                if result:
                    results.append(result)

        # 产量预测 (针对每个作物)
        if DecisionType.YIELD_PREDICTION in decision_types:
            for crop in crops:
                result = await self.predict_yield(crop, sensor_data)
                if result:
                    results.append(result)

        # 种植建议
        if DecisionType.PLANTING in decision_types:
            result = await self.evaluate_planting(farm, sensor_data)
            if result:
                results.append(result)

        return results

    async def create_decision_from_result(
        self,
        farm: Farm,
        result: DecisionResult,
        crop_id: Optional[int] = None,
        device_id: Optional[int] = None
    ) -> AIDecision:
        """
        从决策结果创建数据库记录
        """
        sensor_data = await self.get_latest_sensor_data(farm.id)
        weather = await weather_service.get_current_weather(farm.latitude, farm.longitude)

        input_data = {
            "temperature": sensor_data.temperature,
            "humidity": sensor_data.humidity,
            "soil_moisture": sensor_data.soil_moisture,
            "soil_ph": sensor_data.soil_ph,
        }

        weather_data = {
            "temperature": weather.temperature,
            "humidity": weather.humidity,
            "condition": weather.weather_condition,
        }

        decision = AIDecision(
            farm_id=farm.id,
            crop_id=crop_id,
            device_id=device_id,
            decision_type=result.decision_type,
            title=result.title,
            description=result.description,
            recommendation=result.recommendation,
            action_params=result.action_params,
            confidence=result.confidence,
            priority=result.priority,
            status=DecisionStatus.PENDING,
            input_data=input_data,
            weather_data=weather_data,
            valid_until=result.valid_until,
        )

        self.db.add(decision)
        await self.db.commit()
        await self.db.refresh(decision)

        return decision
