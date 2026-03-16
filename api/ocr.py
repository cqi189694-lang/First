# api/ocr.py
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends

from services.ocr_service import OCRService
from schemas.ocr import OCRResponse
from utils.logger import logger
from utils.auth import get_current_user

router = APIRouter(prefix="/ocr", tags=["ocr"], dependencies=[Depends(get_current_user)])
service = OCRService()


@router.post("/recognize", response_model=OCRResponse)
async def recognize_image(file: UploadFile = File(...)):
    """
    Recognize text from an uploaded image.
    """
    try:
        content = await file.read()
        items = service.recognize_image(content, filename=file.filename)
        return OCRResponse(items=items)
    except Exception as exc:
        logger.error(f"OCR request failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OCR failed",
        )

