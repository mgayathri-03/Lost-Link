import os
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException

from .. import models, auth

router = APIRouter(prefix="/api/uploads", tags=["uploads"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploaded_photos")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MAX_SIZE_MB = 5


@router.post("/photo")
async def upload_photo(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_user),
):
    """
    Free local-disk storage suitable for a small/medium campus deployment.
    LIMITATIONS (explained to the user, see README):
      - Most free hosting platforms (Render/Railway free tier) use an
        ephemeral filesystem — uploaded files are wiped on redeploy/restart.
      - For a persistent free option, swap this for Cloudinary's free tier
        (25 GB storage / 25 GB bandwidth, no credit card) or Supabase Storage
        free tier — both have generous free quotas and simple REST APIs.
      - This function is written so only the storage backend needs to change;
        everything else (photo_url field, frontend <img src>) stays the same.
    """
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail="Only jpg/jpeg/png/webp allowed")

    contents = await file.read()
    if len(contents) > MAX_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File too large (max {MAX_SIZE_MB}MB)")

    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(contents)

    # Served via a static mount in main.py at /photos/<filename>
    return {"photo_url": f"/photos/{filename}"}
