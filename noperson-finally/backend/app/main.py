"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import (
    auth,
    user,
    flyer,
    owner,
    farmer,
    device,
    device_manage,
    device_rental,
    device_activity,
    device_image,
    demand,
    payment,
    message,
    chat,
    notification,
    admin,
    banner,
    feedback,
    file_upload,
    avatar,
    flyer_evaluation,
    flyer_complaint,
    farmer_address,
    ai,
    ai_history,
    weather,
    map_proxy,
    jwt_util,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown


settings = get_settings()

app = FastAPI(
    title="NoPerson API",
    description="无人植保 - 农业无人机服务平台",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — fully open (matches legacy Java config)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers — each preserves the original path prefixes
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(flyer.router)
app.include_router(owner.router)
app.include_router(farmer.router)
app.include_router(device.router)
app.include_router(device_manage.router)
app.include_router(device_rental.router)
app.include_router(device_activity.router)
app.include_router(device_image.router)
app.include_router(demand.router)
app.include_router(payment.router)
app.include_router(message.router)
app.include_router(chat.router)
app.include_router(notification.router)
app.include_router(admin.router)  # /admin/*
app.include_router(admin.router, prefix="/api")  # /api/admin/* (dual-mapped)
app.include_router(banner.router)
app.include_router(feedback.router)
app.include_router(file_upload.router)
app.include_router(avatar.router)
app.include_router(flyer_evaluation.router)
app.include_router(flyer_complaint.router)
app.include_router(farmer_address.router)
app.include_router(ai.router)
app.include_router(ai_history.router)
app.include_router(weather.router)
app.include_router(map_proxy.router)
app.include_router(jwt_util.router)


@app.get("/")
async def root():
    return {"message": "NoPerson API is running"}
