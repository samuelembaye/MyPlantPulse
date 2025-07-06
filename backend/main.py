from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.core.router import router as api_router

app = FastAPI()

# CORS middleware
origins = [
    "http://localhost:8000",
    "http://localhost:5173",
    "https://www.workitout.dev"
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