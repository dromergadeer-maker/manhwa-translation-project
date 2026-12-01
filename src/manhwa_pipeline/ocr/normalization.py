"""Provider-neutral OCR result normalization.

This module intentionally uses only the Python standard library. It does not
install or initialize an OCR model; callers inject the OCR provider function.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from math import isfinite
from pathlib import Path
from typing import Any, Callable, Mapping, Optional


Point = tuple[float, float]


@dataclass(frozen=True)
class OCRRegion:
    """One recognized text region with geometry and optional confidence."""

    text_id: str
    text: str
    polygon: tuple[Point, ...] = ()
    confidence: Optional[float] = None
    language: Optional[str] = None

    @property
    def bbox(self) -> Optional[tuple[float, float, float, float]]:
        if not self.polygon:
            return None
        xs = [point[0] for point in self.polygon]
        ys = [point[1] for point in self.polygon]
        return (min(xs), min(ys), max(xs), max(ys))


@dataclass(frozen=True)
class OCRPageResult:
    """Canonical OCR result for a single page."""

    page_id: str
    image: str
    engine: str
    regions: tuple[OCRRegion, ...] = ()
    status: str = "completed"
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "page_id": self.page_id,
            "image": self.image,
            "engine": self.engine,
            "status": self.status,
            "regions": [
                {
                    **asdict(region),
                    "polygon": [list(point) for point in region.polygon],
                    "bbox": list(region.bbox) if region.bbox else None,
                }
                for region in self.regions
            ],
            "metadata": dict(self.metadata),
        }


def _number(value: Any) -> Optional[float]:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if isfinite(result) else None


def _polygon(value: Any) -> tuple[Point, ...]:
    """Accept an N×2 polygon or an xyxy rectangle; reject malformed geometry."""
    if value is None:
        return ()
    try:
        values = list(value)
    except TypeError:
        return ()

    if len(values) == 4 and all(_number(v) is not None for v in values):
        x1, y1, x2, y2 = (_number(v) for v in values)
        assert x1 is not None and y1 is not None and x2 is not None and y2 is not None
        return ((x1, y1), (x2, y1), (x2, y2), (x1, y2))

    points: list[Point] = []
    for point in values:
        try:
            pair = list(point)
        except TypeError:
            return ()
        if len(pair) != 2:
            return ()
        x, y = _number(pair[0]), _number(pair[1])
        if x is None or y is None:
            return ()
        points.append((x, y))
    return tuple(points) if len(points) >= 3 else ()


def _is_legacy_detection(item: Any) -> bool:
    if not isinstance(item, (list, tuple)) or len(item) != 2:
        return False
    box, recognition = item
    return (
        isinstance(recognition, (list, tuple))
        and len(recognition) >= 1
        and _polygon(box) != ()
    )


def _record(item: Any, index: int) -> OCRRegion:
    if _is_legacy_detection(item):
        box, recognition = item
        text = recognition[0]
        score = recognition[1] if len(recognition) > 1 else None
        return OCRRegion(
            text_id=f"text_{index:05d}",
            text="" if text is None else str(text),
            polygon=_polygon(box),
            confidence=_number(score),
        )

    if not isinstance(item, Mapping):
        raise ValueError(f"Unsupported OCR record at index {index}: {type(item).__name__}")

    text = item.get("text", item.get("transcription", ""))
    box = item.get("polygon", item.get("box", item.get("bbox")))
    confidence = item.get("confidence", item.get("score"))
    language = item.get("language", item.get("lang"))
    text_id = item.get("text_id", f"text_{index:05d}")

    return OCRRegion(
        text_id=str(text_id),
        text="" if text is None else str(text),
        polygon=_polygon(box),
        confidence=_number(confidence),
        language=str(language) if language is not None else None,
    )


def normalize_ocr_output(
    raw_output: Any,
    *,
    page_id: str,
    image: str,
    engine: str,
) -> OCRPageResult:
    """Normalize common dictionary, record-list and PaddleOCR 2.x outputs.

    Supported forms:
    - [{"text": ..., "box"/"bbox": ..., "confidence"/"score": ...}, ...]
    - {"texts"|"results"|"ocr"|"data"|"items": [...]}
    - PaddleOCR 2.x: [[polygon, (recognized_text, confidence)], ...]
      (also accepts the common one-page outer wrapper)
    - PaddleOCR result dictionaries with rec_texts, rec_scores and dt_polys
      (or dt_boxes).
    """
    if raw_output is None:
        records: list[Any] = []
    elif isinstance(raw_output, Mapping):
        if "rec_texts" in raw_output:
            texts = list(raw_output.get("rec_texts") or [])
            scores = list(raw_output.get("rec_scores") or [])
            boxes = list(raw_output.get("dt_polys", raw_output.get("dt_boxes", [])) or [])
            records = [
                {
                    "text": text,
                    "confidence": scores[i] if i < len(scores) else None,
                    "polygon": boxes[i] if i < len(boxes) else None,
                }
                for i, text in enumerate(texts)
            ]
        else:
            container = next(
                (raw_output[key] for key in ("regions", "texts", "results", "ocr", "data", "items")
                 if isinstance(raw_output.get(key), list)),
                None,
            )
            if container is not None:
                records = container
            elif "text" in raw_output or "transcription" in raw_output:
                records = [raw_output]
            else:
                raise ValueError("Unsupported OCR dictionary: no recognized record container")
    elif isinstance(raw_output, (list, tuple)):
        records = list(raw_output)
        # PaddleOCR 2.x commonly wraps the page's detections in one outer list.
        if len(records) == 1 and isinstance(records[0], (list, tuple)):
            first = records[0]
            # Unwrap only when the first child is itself a detection pair.
            # A direct, unwrapped detection list must remain untouched.
            if first and _is_legacy_detection(first[0]):
                records = list(first)
            elif not first:
                records = []
    else:
        raise ValueError(f"Unsupported OCR output type: {type(raw_output).__name__}")

    regions = tuple(_record(item, index) for index, item in enumerate(records, start=1))
    return OCRPageResult(
        page_id=str(page_id),
        image=str(image),
        engine=str(engine),
        regions=regions,
        status="completed",
        metadata={"raw_region_count": len(records)},
    )


class CallableOCRAdapter:
    """Inject an OCR callable without coupling the pipeline to a vendor SDK."""

    def __init__(self, ocr_function: Callable[[str], Any], engine_name: str):
        if not callable(ocr_function):
            raise TypeError("ocr_function must be callable")
        if not engine_name.strip():
            raise ValueError("engine_name must not be empty")
        self.ocr_function = ocr_function
        self.name = engine_name

    def recognize(
        self,
        image_path: str | Path,
        *,
        page_id: str | None = None,
    ) -> OCRPageResult:
        """Recognize one image, preferring an explicit manifest page ID.

        The filename stem is only a fallback. Callers that manage a page
        manifest should pass its stable ID so persistence and resume logic
        cannot silently diverge from the manifest.
        """
        path = Path(image_path)
        if not path.is_file():
            raise FileNotFoundError(path)
        resolved_page_id = path.stem if page_id is None else str(page_id)
        resolved_page_id = resolved_page_id.strip()
        if not resolved_page_id:
            raise ValueError("page_id must not be empty")
        raw = self.ocr_function(str(path))
        return normalize_ocr_output(
            raw,
            page_id=resolved_page_id,
            image=path.name,
            engine=self.name,
        )
