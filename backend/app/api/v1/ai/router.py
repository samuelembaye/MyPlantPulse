from fastapi import APIRouter
from app.api.v1.ai.endpoints.generation import router as generation_router

router = APIRouter()

router.include_router(generation_router)