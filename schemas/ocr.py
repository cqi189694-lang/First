# schemas/ocr.py
from typing import List, Optional
from pydantic import BaseModel, Field


class OCRItem(BaseModel):
    text: str = Field(..., description="Recognized text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    box: Optional[list] = Field(None, description="Bounding box points")


class OCRResponse(BaseModel):
    items: List[OCRItem] = Field(..., description="OCR results")
