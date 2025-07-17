from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.core.router import router as api_router

app = FastAPI(title="PlantPulse API", description="API for plant care management")

# CORS middleware
origins = [
    "http://localhost:8000",
    "http://localhost:5173",
    "http://localhost:3000",  # Common React dev server port
    # Add your plant app domain here when deployed
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/v1")