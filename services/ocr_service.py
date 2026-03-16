# services/ocr_service.py
from __future__ import annotations

from typing import List, Optional
import tempfile
import os

from paddleocr import PaddleOCR

from config import settings
from utils.logger import logger


class OCRService:
    _ocr: Optional[PaddleOCR] = None

    def _get_ocr(self) -> PaddleOCR:
        if self._ocr is None:
            logger.info("Initializing PaddleOCR engine")
            self._ocr = PaddleOCR(
                use_angle_cls=settings.OCR_USE_ANGLE_CLS,
                lang=settings.OCR_LANG,
                use_gpu=settings.OCR_USE_GPU,
            )
        return self._ocr

    def recognize_image(self, image_bytes: bytes, filename: str | None = None) -> List[dict]:
        ocr = self._get_ocr()
        suffix = ""
        if filename and "." in filename:
            suffix = "." + filename.rsplit(".", 1)[-1]

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(image_bytes)
                temp_path = tmp.name

            result = ocr.ocr(temp_path, cls=settings.OCR_USE_ANGLE_CLS)
            if not result:
                return []

            lines = result[0] if result and isinstance(result[0], list) else result
            lines = lines or []
            output = []
            for item in lines:
                box = item[0]
                text, confidence = item[1]
                output.append(
                    {
                        "text": text,
                        "confidence": float(confidence),
                        "box": box,
                    }
                )
            return output
        except Exception as exc:
            logger.error(f"OCR failed: {exc}")
            raise
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    logger.warning(f"Failed to remove temp file: {temp_path}")
