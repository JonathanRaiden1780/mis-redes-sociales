"""Image upload and enhancement service."""

import os
import logging
import hashlib
from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles

logger = logging.getLogger(__name__)

# Configuration
UPLOAD_DIR = "/home/jonathanh/proyectos/mis-redes-sociales/data/uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)


@dataclass
class UploadResult:
    """Result of image upload."""
    success: bool
    filename: str = ""
    url: str = ""
    width: int = 0
    height: int = 0
    error: str = ""


router = APIRouter(prefix="/api/upload", tags=["upload"])


@router.post("/image")
async def upload_image(file: UploadFile = File(...)):
    """Upload a product image."""
    # Validate file extension
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no permitido. Usa: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Archivo muy grande. Máximo: {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    # Generate unique filename
    file_hash = hashlib.md5(content).hexdigest()[:12]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file_hash}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    # Save file
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Get image dimensions
    try:
        from PIL import Image
        with Image.open(filepath) as img:
            width, height = img.size
    except Exception as e:
        logger.warning(f"Could not read image dimensions: {e}")
        width, height = 0, 0
    
    logger.info(f"Image uploaded: {filename} ({width}x{height})")
    
    return {
        "success": True,
        "filename": filename,
        "url": f"/uploads/{filename}",
        "width": width,
        "height": height,
    }


@router.get("/images")
async def list_images():
    """List uploaded images."""
    images = []
    for filename in sorted(os.listdir(UPLOAD_DIR), reverse=True):
        ext = os.path.splitext(filename)[1].lower()
        if ext in ALLOWED_EXTENSIONS:
            filepath = os.path.join(UPLOAD_DIR, filename)
            try:
                from PIL import Image
                with Image.open(filepath) as img:
                    width, height = img.size
            except Exception:
                width, height = 0, 0
            
            images.append({
                "filename": filename,
                "url": f"/uploads/{filename}",
                "width": width,
                "height": height,
            })
    
    return {"images": images}


@router.delete("/images/{filename}")
async def delete_image(filename: str):
    """Delete an uploaded image."""
    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return {"success": True}
    raise HTTPException(status_code=404, detail="Image not found")