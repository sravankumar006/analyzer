from fastapi import APIRouter
from app.api.v1.endpoints import health, varc, strategies, ai

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(varc.router, prefix="/learn/varc", tags=["VARC Learning Engine"])
api_router.include_router(strategies.router, prefix="/strategies", tags=["Strategy Bank"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI Explanation Engine"])
