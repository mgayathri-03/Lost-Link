import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routers import auth, items, matches, notifications, admin, uploads

# Creates tables if they don't exist. For production schema evolution,
# use Alembic migrations instead (see backend/alembic/).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LostLink API",
    description="Campus Lost & Found platform — rule-based matching, no AI/ML.",
    version="1.0.0",
)

FRONTEND_ORIGINS = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploaded_photos")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/photos", StaticFiles(directory=UPLOAD_DIR), name="photos")

app.include_router(auth.router)
app.include_router(items.router)
app.include_router(matches.router)
app.include_router(notifications.router)
app.include_router(admin.router)
app.include_router(uploads.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "LostLink API"}
