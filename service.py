# service.py
import io
import cv2
import numpy as np
import logging
from fastapi import FastAPI, UploadFile, File, Response, HTTPException
from anonymizer import Anonymizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Anonymizer (Faces + Plates)", version="1.0.0")

try:
    ANON = Anonymizer()
    logger.info("Anonymizer service initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize anonymizer: {e}")
    raise

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "anonymizer"}

@app.post("/anonymize")
async def anonymize_endpoint(file: UploadFile = File(...)):
    """Anonymize faces and license plates in uploaded image"""
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        logger.info(f"Processing image: {file.filename}, type: {file.content_type}, size: {file.size}")
        
        data = await file.read()
        if len(data) == 0:
            raise HTTPException(status_code=400, detail="Empty file")
            
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Unsupported or corrupt image format")
        
        # Anonymize the image
        out = ANON.anonymize(img)
        
        # Encode result
        ok, encoded = cv2.imencode(".jpg", out, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
        if not ok:
            raise HTTPException(status_code=500, detail="Failed to encode result image")
            
        logger.info(f"Successfully processed image: {file.filename}")
        return Response(content=encoded.tobytes(), media_type="image/jpeg")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing {file.filename}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")