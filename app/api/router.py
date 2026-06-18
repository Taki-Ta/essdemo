from fastapi import APIRouter

from app.api.routes import auth, health, orders, user

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(health.router, tags=["health"])
api_router.include_router(orders.router, tags=["orders"])
api_router.include_router(user.router, tags=["user"])
