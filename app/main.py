from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import setting
from fastapi.staticfiles import StaticFiles
import os

from app.crud.applicationMangment import app_router
from app.crud.jobManagment import job_router
from app.api.auth import auth_router
from app.core.database import Base, engine

app = FastAPI(
    title="Nova ATS API",
    description="A futuristic Applicant Tracking System with automated ranking.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

if setting.STORAGE_MODE == "local":
    if not os.path.exists(setting.UPLOAD_DIR):
        os.makedirs(setting.UPLOAD_DIR)
    app.mount("/static", StaticFiles(directory=setting.UPLOAD_DIR), name="static")

app.include_router(auth_router)
app.include_router(job_router)
app.include_router(app_router)


async def createTable():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        

@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "online",
        "message": "NovaCore API is running",
        "environment": setting.STORAGE_MODE
    }