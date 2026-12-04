"""Small, dependency-free metrics for reproducible comic OCR comparisons.

Geometry matching uses axis-aligned bounding-box IoU. It is a practical baseline,
not a substitute for polygon-level matching or human review.
"""
from __future__ import annotations

import argparse
import json
import re
from math import isfinite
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
        coordinates = tuple(float(v) for v in value)
    except (TypeError, ValueError):
        return None
    if len(coordinates) != 4:
        return None
    x1, y1, x2, y2 = coordinates
    # NaN/Infinity can otherwise leak through comparisons and poison IoU scores.
    if not all(isfinite(v) for v in coordinates) or x2 <= x1 or y2 <= y1:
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


def _match_regions(
    refs: list[dict[str, Any]],
    preds: list[dict[str, Any]],
    *,
    iou_threshold: float,
) -> list[tuple[int, int, float]]:
    """Return a maximum-cardinality one-to-one matching above the IoU threshold.

    A greedy highest-IoU-first assignment can strand a second reference region
    even when a valid two-pair assignment exists. This augmenting-path matcher
    maximizes the number of valid pairs; it visits higher-IoU candidates first
    for deterministic tie preference, but does not claim globally maximum total IoU.
    """
    adjacency: list[list[tuple[int, float]]] = []
    for ref in refs:
        rb = _bbox(ref)
        candidates: list[tuple[int, float]] = []
        if rb is not None:
            for pi, pred in enumerate(preds):
                pb = _bbox(pred)
                if pb is not None:
                    score = _iou(rb, pb)
                    if score >= iou_threshold:
                        candidates.append((pi, score))
        candidates.sort(key=lambda item: (-item[1], item[0]))
        adjacency.append(candidates)

    prediction_to_reference: dict[int, int] = {}

    def augment(reference_index: int, visited_predictions: set[int]) -> bool:
        for prediction_index, _score in adjacency[reference_index]:
            if prediction_index in visited_predictions:
                continue
            visited_predictions.add(prediction_index)
            previous_reference = prediction_to_reference.get(prediction_index)
            if previous_reference is None or augment(previous_reference, visited_predictions):
                prediction_to_reference[prediction_index] = reference_index
                return True
        return False

    # Constrained references first reduces unnecessary reassignments. The
    # augmenting-path step still guarantees maximum cardinality.
    reference_order = sorted(
        range(len(refs)),
        key=lambda ri: (len(adjacency[ri]), -adjacency[ri][0][1] if adjacency[ri] else 0.0, ri),
    )
    for reference_index in reference_order:
        augment(reference_index, set())

    matches = []
    for prediction_index, reference_index in prediction_to_reference.items():
        score = next(
            score for candidate_index, score in adjacency[reference_index]
            if candidate_index == prediction_index
        )
        matches.append((reference_index, prediction_index, score))
    return sorted(matches, key=lambda item: item[0])


def _reading_order_metrics(matches: list[tuple[int, int, float]]) -> dict[str, Any]:
    """Measure pairwise order agreement among geometrically matched regions."""
    concordant = 0
    discordant = 0
    for left in range(len(matches)):
        _ref_left, pred_left, _ = matches[left]
        for right in range(left + 1, len(matches)):
            _ref_right, pred_right, _ = matches[right]
            # Matches are sorted by reference index, so reference order is ascending.
            if pred_left < pred_right:
                concordant += 1
            else:
                discordant += 1
    pairs = concordant + discordant
    return {
        "matched_region_pairs": pairs,
        "concordant_pairs": concordant,
        "discordant_pairs": discordant,
        "pairwise_accuracy": concordant / pairs if pairs else None,
    }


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

    matches = _match_regions(refs, preds, iou_threshold=iou_threshold)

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
            "matching": "maximum_cardinality_augmenting_paths",
            "matched_pairs": [
                {"reference_index": ri, "prediction_index": pi, "bbox_iou": score}
                for ri, pi, score in matches
            ],
        },
        "reading_order": _reading_order_metrics(matches),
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
            "Detection uses maximum-cardinality one-to-one matching over axis-aligned bbox IoU candidates; ties prefer higher IoU locally, not a globally maximum IoU sum.",
            "Invalid, non-finite, or degenerate geometry is treated as an unmatched region.",
            "Reading-order pairwise accuracy is computed only among geometrically matched regions; missed and extra regions are reported separately.",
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
