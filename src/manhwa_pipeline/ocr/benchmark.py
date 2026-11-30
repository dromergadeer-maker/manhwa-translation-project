"""Small, dependency-free metrics for reproducible comic OCR comparisons.

Geometry matching uses axis-aligned bounding-box IoU. It is a practical baseline,
not a substitute for polygon-level matching or human review.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Iterable


def _bbox(region: dict[str, Any]) -> tuple[float, float, float, float] | None:
    value = region.get("bbox")
    if value is None and region.get("polygon"):
        points = region["polygon"]
        try:
            xs = [float(p[0]) for p in points]
            ys = [float(p[1]) for p in points]
            value = [min(xs), min(ys), max(xs), max(ys)]
        except (TypeError, ValueError, IndexError):
            return None
    try:
        x1, y1, x2, y2 = (float(v) for v in value)
    except (TypeError, ValueError):
        return None
    if x2 <= x1 or y2 <= y1:
        return None
    return x1, y1, x2, y2


def _iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    left, top = max(a[0], b[0]), max(a[1], b[1])
    right, bottom = min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0.0, right - left) * max(0.0, bottom - top)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    union = area_a + area_b - intersection
    return intersection / union if union else 0.0


def _clean(text: str) -> str:
    # Case-insensitive; ignore whitespace differences but preserve punctuation.
    return re.sub(r"\\s+", "", text).casefold()


def _edit_distance(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (char_a != char_b),
            ))
        previous = current
    return previous[-1]


def _word_error(reference: str, hypothesis: str) -> tuple[int, int]:
    ref_words, hyp_words = reference.split(), hypothesis.split()
    previous = list(range(len(hyp_words) + 1))
    for i, word in enumerate(ref_words, 1):
        current = [i]
        for j, candidate in enumerate(hyp_words, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (word != candidate),
            ))
        previous = current
    return previous[-1], len(ref_words)


def _ordered_text(regions: Iterable[dict[str, Any]]) -> str:
    return " ".join(str(r.get("text", "")) for r in regions)


def evaluate_page(
    reference: dict[str, Any],
    prediction: dict[str, Any],
    *,
    iou_threshold: float = 0.5,
) -> dict[str, Any]:
    """Compare one manually annotated page with one normalized OCR page."""
    if not 0.0 <= iou_threshold <= 1.0:
        raise ValueError("iou_threshold must be between 0 and 1")
    refs = list(reference.get("regions", []))
    preds = list(prediction.get("regions", []))

    candidates: list[tuple[float, int, int]] = []
    for ri, ref in enumerate(refs):
        rb = _bbox(ref)
        if rb is None:
            continue
        for pi, pred in enumerate(preds):
            pb = _bbox(pred)
            if pb is not None:
                score = _iou(rb, pb)
                if score >= iou_threshold:
                    candidates.append((score, ri, pi))
    candidates.sort(reverse=True)

    used_refs: set[int] = set()
    used_preds: set[int] = set()
    matches: list[tuple[int, int, float]] = []
    for score, ri, pi in candidates:
        if ri not in used_refs and pi not in used_preds:
            used_refs.add(ri)
            used_preds.add(pi)
            matches.append((ri, pi, score))

    ref_text = _clean(_ordered_text(refs))
    pred_text = _clean(_ordered_text(preds))
    char_errors = _edit_distance(ref_text, pred_text)
    word_errors, word_count = _word_error(
        _ordered_text(refs).casefold(), _ordered_text(preds).casefold()
    )
    tp, fn, fp = len(matches), len(refs) - len(matches), len(preds) - len(matches)
    precision = tp / (tp + fp) if tp + fp else (1.0 if not refs else 0.0)
    recall = tp / (tp + fn) if tp + fn else (1.0 if not preds else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return {
        "page_id": reference.get("page_id", prediction.get("page_id")),
        "engine": prediction.get("engine", "unspecified"),
        "language": reference.get("language", "en"),
        "region_detection": {
            "true_positive": tp, "false_positive": fp, "false_negative": fn,
            "precision": precision, "recall": recall, "f1": f1,
            "iou_threshold": iou_threshold,
            "matched_pairs": [
                {"reference_index": ri, "prediction_index": pi, "bbox_iou": score}
                for ri, pi, score in matches
            ],
        },
        "transcription": {
            "character_errors": char_errors,
            "reference_characters": len(ref_text),
            "cer": char_errors / len(ref_text) if ref_text else (0.0 if not pred_text else 1.0),
            "word_errors": word_errors,
            "reference_words": word_count,
            "wer": word_errors / word_count if word_count else (0.0 if not _ordered_text(preds).strip() else 1.0),
            "exact_page_text": ref_text == pred_text,
        },
        "counts": {"reference_regions": len(refs), "predicted_regions": len(preds)},
        "notes": [
            "CER ignores whitespace and letter case but preserves punctuation.",
            "WER is whitespace-tokenized and case-insensitive; punctuation remains attached.",
            "Page transcription metrics use supplied region order; keep both lists in reading order.",
            "Detection uses greedy one-to-one matching by bounding-box IoU, not polygon IoU.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, help="Manual page annotation JSON")
    parser.add_argument("--prediction", required=True, help="Normalized OCRPageResult JSON")
    parser.add_argument("--output", help="Optional path for the JSON report")
    parser.add_argument("--iou-threshold", type=float, default=0.5)
    args = parser.parse_args()

    reference = json.loads(Path(args.reference).read_text(encoding="utf-8"))
    prediction = json.loads(Path(args.prediction).read_text(encoding="utf-8"))
    report = evaluate_page(reference, prediction, iou_threshold=args.iou_threshold)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
