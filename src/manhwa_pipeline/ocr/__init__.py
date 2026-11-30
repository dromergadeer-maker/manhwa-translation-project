"""OCR interfaces and provider-neutral result normalization."""

from .normalization import CallableOCRAdapter, OCRPageResult, OCRRegion, normalize_ocr_output

__all__ = [
    "CallableOCRAdapter",
    "OCRPageResult",
    "OCRRegion",
    "normalize_ocr_output",
]
