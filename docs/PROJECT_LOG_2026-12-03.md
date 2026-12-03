# Project Log — 2026-12-03

## Repository verification
- Repository: `dromergadeer-maker/manhwa-translation-project`
- Working branch: `project-revival`
- Verified branch head: `ecd0f8dcb69140b64dfcd2959f6fcdcff4ce0774`
- The branch head is the documented OCR benchmark CI verification commit; no newer commit was present during this review.
- No writes were made to `main`; no source files or legacy files were modified in this session.

## CI verification
- Workflow: Python tests
- Run: [46933540727](https://github.com/dromergadeer-maker/manhwa-translation-project/actions/runs/46933540727)
- Event: push
- Commit: `ecd0f8dcb69140b64dfcd2959f6fcdcff4ce0774`
- Job: `unit-tests`
- Result: success
- Runtime: Python 3.11.18
- Test result from job log: 17 tests passed in 0.005 seconds.
- The test suite currently verifies OCR normalization, stable manifest page IDs, geometric region matching, and reading-order metrics. It does not measure real OCR accuracy.

## Engineering review
The current benchmark implementation was re-read. Confirmed capabilities:
- Character error rate (CER) on concatenated page text, case-insensitive and whitespace-insensitive, with punctuation preserved.
- Word error rate (WER) on whitespace-tokenized page text, case-insensitive.
- One-to-one region detection matching using maximum-cardinality augmenting paths over axis-aligned bounding-box IoU candidates.
- Pairwise reading-order agreement among geometrically matched regions.

Known measurement limitations to preserve in future work:
- Bounding-box IoU is approximate for irregular speech bubbles and rotated/polygonal regions.
- Page-level CER/WER combine transcription quality with missed/extra region effects; matched-region transcription metrics would help separate these error sources.
- Reading-order agreement is computed only among geometrically matched regions.
- Confidence calibration, throughput across repeated runs, peak memory, and cost are not yet benchmarked.
- No manually verified ground truth has been supplied; therefore no real CER/WER or detection-accuracy claim is justified.

## Current experiment status
Private English OCR reconnaissance remains:
- 5 pages
- 10 successful engine-page runs
- 0 failed runs
- PaddleOCR PP-OCRv6 mean elapsed time reported as approximately 12.84 s/page
- EasyOCR mean elapsed time reported as approximately 26.93 s/page
- These are single-run observations from the supplied report, not controlled speed benchmarks.
- PaddleOCR remains a provisional first candidate, not a final selection.

## Intake status for legacy notebooks
The owner intends to provide prior OCR, stitching, and useful supporting notebooks for comparative review. No notebook file was available to inspect during this session. Do not infer notebook contents or claim any integration until files are actually received and audited.

## Next engineering actions
1. Obtain manually verified text and region boxes for one representative English page, beginning with `page_001_002`.
2. Evaluate both engine outputs against the same ground truth and inspect substitutions, omissions, extra detections, and reading order separately.
3. Extend benchmark reporting with matched-region transcription metrics only after defining and testing the aggregation semantics.
4. Review supplied OCR and stitching notebooks privately; inventory dependencies, execution state, data handling, and reusable algorithms before extracting code.
5. Preserve English OCR and English→Arabic as the primary implementation path. Keep Korean, Simplified/Traditional Chinese, and Japanese as secondary paths selected by actual page/region language detection.
