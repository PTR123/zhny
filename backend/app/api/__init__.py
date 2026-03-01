"""
API module initialization
"""
from fastapi import APIRouter
from app.api import auth, users, farms, devices, sensor_data, crops, alerts, ai_decision, superadmin

api_router = APIRouter()

# Include all API routers
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(superadmin.router)
api_router.include_router(farms.router)
api_router.include_router(devices.router)
api_router.include_router(sensor_data.router)
api_router.include_router(crops.router)
api_router.include_router(alerts.router)
api_router.include_router(ai_decision.router)
