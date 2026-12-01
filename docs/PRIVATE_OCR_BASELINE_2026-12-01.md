# Private English OCR Baseline — 2026-12-01

## Scope

Owner-provided text-only report from the private Google Colab trial. Five English-translated comic pages were processed by both PaddleOCR PP-OCRv6 and EasyOCR.

- Pages: 5
- Engine-page runs: 10
- Successful runs: 10
- Failed runs: 0
- Ground truth: not supplied
- Accuracy: **not measured**

No source page images, full transcriptions, private annotations, or raw OCR JSON are stored in this public repository.

## Per-page timings and detection counts

| Page | PaddleOCR regions | PaddleOCR seconds | EasyOCR regions | EasyOCR seconds |
|---|---:|---:|---:|---:|
| page_001_002 | 9 | 13.8171 | 9 | 24.8059 |
| page_002_003 | 5 | 10.0260 | 5 | 28.0044 |
| page_003_004 | 12 | 12.6508 | 12 | 28.5559 |
| page_004_005 | 11 | 13.2306 | 11 | 22.5030 |
| page_005_007 | 21 | 14.4635 | 38 | 30.7807 |
| **Mean time** | — | **12.84** | — | **26.93** |

PaddleOCR's mean per-page time was approximately 2.10× faster in this single run. This is descriptive only: there were no repeated trials, no separately reported warm-up time, and no memory measurements.

## Qualitative findings

1. Both engines returned the same region count on the first four pages.
2. The dense `page_005_007` produced a much larger EasyOCR region count (38 vs 21). This is a divergence signal, not proof that one engine detected the correct number of regions.
3. EasyOCR's output on that page contains numerous fragmented and very low-confidence strings.
4. PaddleOCR's output is generally more coherent in the supplied summary, but it also contains transcription errors and stray non-English glyphs.
5. PaddleOCR sometimes reports very high confidence for visibly questionable words. Provider confidence is therefore not a correctness guarantee; cross-provider confidence values must not be compared as if they share one calibrated scale.
6. On the first four pages, the two engines often identify the same number of regions, but equal counts do not prove that the boxes or transcriptions match.

## Provisional engineering decision

- Keep PaddleOCR PP-OCRv6 as the first English candidate for the next controlled test, mainly due to its speed and the qualitative readability of these outputs.
- Keep EasyOCR as an independent baseline/fallback.
- Do not declare a winner yet. No CER, WER, region precision, recall, or F1 can be computed without manually verified ground truth and the saved region geometry.
- Keep raw outputs private and preserve their original engine/version metadata. Do not feed LLM corrections into the raw OCR comparison; correction must be measured as a separate stage.

## Next validation gate

1. Manually transcribe and annotate `page_001_002` in reading order.
2. Run the existing evaluator on both saved predictions.
3. Review `page_005_007` as a hard case for small text, false detections, segmentation, and non-English glyph contamination.
4. Repeat timing runs if performance ranking will influence deployment; separate model initialization/warm-up from steady-state page processing.
5. Add Korean, Chinese (Simplified/Traditional as relevant), and Japanese test pages only after the English baseline protocol is stable.

## Reproducibility limitation

This document is based on the owner-provided readable summary only. The ZIP's complete raw JSON files and environment metadata have not been independently inspected in this run. The exact OCR text is intentionally omitted from the public repository.
