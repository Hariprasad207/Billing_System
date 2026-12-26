from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="Backend API for the pharmacy billing system",
    version="1.0.0",)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router, prefix= settings.api_v1_prefix)
app.include_router(users_router, prefix= settings.api_v1_prefix)

@app.get("/health",tags=["Health"])
def health_check():
    return{
        "status":"healthy",
        "application":settings.app_name,
    }
