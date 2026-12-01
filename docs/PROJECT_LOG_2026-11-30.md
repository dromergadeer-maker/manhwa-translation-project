# Project Log — 2026-11-30

## Session outcome

This entry records the owner's clarification and the repository state at the end of this session. It is intended as a durable hand-off; future work must inspect this log and `PROJECT_STATUS.md` rather than relying on chat memory.

## Confirmed language strategy

- Typical input is an English-translated edition of Korean manhwa, Chinese manhua, or Japanese manga.
- Primary OCR target: **English**.
- Default translation direction: **English → Arabic**.
- Secondary OCR/source-language paths remain required: **Korean, Chinese (Simplified/Traditional where relevant), and Japanese**.
- Detect the language actually present on each page or text region. The work's original language does not determine the language of the supplied page.
- This is a priority change, not removal of CJK/Japanese support.

## Repository changes made in this session

Branch: `project-revival`

1. Updated `PROJECT_STATUS.md` to make English-first OCR and English → Arabic explicit, retain multilingual support, and change the next benchmark target to an English-translated page.
   - Commit: `fbf25aba1cdc790cc032227aff609f683f69521f`
2. Updated `docs/ENGINEERING_AUDIT_2026-11-30.md` with the language-priority clarification and the implications for configurable language routing.
   - Commit: `dbc93afde5434971687b7e616fccd24549f6b7b0`
3. Verified the branch head resolves to `dbc93afde5434971687b7e616fccd24549f6b7b0`.

## Existing verified engineering state (not newly re-tested in this session)

- OCR normalization package and provider-neutral contracts exist.
- Six standard-library unit tests and a GitHub Actions workflow exist.
- Previously recorded successful CI run: `46371160411` (success). It validates normalization contract tests only, not OCR model accuracy or end-to-end legacy notebook execution.
- No representative-page OCR benchmark has been run yet.
- No OCR engine has been selected based on a real comparative benchmark.
- Legacy notebook and original code text files remain preserved; do not overwrite/delete them. Do not modify `main` without explicit approval.

## Next task

Build a reproducible **English OCR benchmark harness** and reference-annotation format. Compare suitable OCR candidates on the same representative English-translated comic page, recording text omissions/substitutions, region detection, reading order, confidence calibration, runtime, setup friction, and resource use. Add Korean, Chinese, and Japanese regression samples when representative pages become available. Do not claim benchmark results until a real sample has been tested.

## Automation

The scheduled task **"تطوير مشروع المانهوا"** is enabled with a daily flexible schedule in `Africa/Cairo`, approximately targeting 19:00. Its instructions now include the English-first strategy, secondary multilingual paths, repository-first continuity, non-destructive development, and evidence-based reporting. This is a flexible scheduled target, not a guarantee of an exact execution time or continuous background work.

## Safety and scope

No original project file was edited or deleted in this session. No chapter image, API key, or secret was added to the public repository. No purchase or paid service was initiated. All repository changes were confined to `project-revival`.


## Work session — OCR benchmark foundation

Added:
- `src/manhwa_pipeline/ocr/benchmark.py`: dependency-free evaluator and command-line entry point.
- `tests/test_ocr_benchmark.py`: five tests for perfect output, missing/extra regions, polygon-to-bbox conversion, case/whitespace normalization, and invalid IoU thresholds.
- `docs/ENGLISH_OCR_BENCHMARK.md`: annotation format, fair-comparison protocol, command usage, metric definitions, and next gate.

Metrics currently implemented:
- CER and WER from page text in supplied reading order.
- Region precision/recall/F1 using greedy one-to-one bounding-box IoU (default 0.50).
- Exact normalized page text and per-match IoU diagnostics.

Validation:
- Initial CI exposed a whitespace normalization defect. The defect was fixed in commit `d54c4499507289343520e394ee746ae79fa8106e`.
- Latest CI run for that code: `46450612819`, conclusion **success**; 11 unit tests passed.
- Later documentation/status updates were committed after that run; their own CI run must be checked separately before claiming the very latest branch head is green.

Important boundary:
- No actual page image has been tested.
- No OCR engine comparison has been run.
- No engine is selected.
- Unit fixtures validate metric calculations only; they are not accuracy results.

Next action: obtain one representative English-translated page, annotate all visible text regions and reading order, then run at least two OCR candidates on the same image. Keep all page images and private annotations outside this public repository.


## Candidate research update

A research-only shortlist was added to `docs/ENGLISH_OCR_BENCHMARK.md`:
- First comparison: PaddleOCR PP-OCRv6 vs EasyOCR, using raw outputs on identical pages.
- PP-OCRv6 is the current Paddle general OCR candidate for English/Chinese/Japanese; the official overview lists a 50-language set but does not list Korean in that set. Korean therefore needs a separately verified path.
- EasyOCR is an independent baseline with documented CPU-only mode and bounding-box/text/confidence output.
- ComiQ is recorded only as a comic-specific architecture lead for later bubble grouping/correction, not as a dependency or chosen engine.

These are candidates from documentation review only. No model was installed or run, and no accuracy claim is made. Sources are linked in the benchmark protocol.


## Work session — Private Colab OCR execution path (2026-11-30)

Owner clarified that uploading comic pages to the ChatGPT conversation is not practical because of usage/attachment limits. The agreed alternative is temporary Google Colab processing, with the assistant analyzing exported text-only results.

Added on `project-revival`:
- `experiments/colab/English_Comic_OCR_Private_Benchmark_v0_1.ipynb`: mobile-friendly notebook to upload 3–5 private page images, run PaddleOCR PP-OCRv6 and EasyOCR in CPU mode, and export normalized OCR text, geometry, confidence, timings, versions, and errors.
- `docs/PRIVATE_COLAB_OCR_TRIAL.md`: Android-oriented run instructions, privacy note, and interpretation limits.

Privacy boundary:
- The page images are uploaded to a temporary Google Colab runtime, not to GitHub and not to ChatGPT.
- The notebook export ZIP intentionally excludes source images.
- Colab processes images on Google's infrastructure; the user was informed of this before agreeing.
- No Drive mount is used.

Benchmark boundary:
- This first Colab run captures real model outputs and runtime, but does not calculate accuracy. A manually verified reference annotation is still needed for CER/WER and region detection metrics.
- Both engines are configured for CPU for a controlled first baseline. GPU comparison, if warranted, must be a separate recorded experiment.
- No engine winner is selected before reviewing representative pages.


## Work session — first private OCR reconnaissance results (2026-12-01)

The owner returned the text-only summary from the private Colab trial. It reports five English-translated comic pages and 10 successful engine-page runs (five pages × two engines), with zero failed runs.

### Descriptive timing summary

| Page | PaddleOCR PP-OCRv6 (s) | EasyOCR (s) |
|---|---:|---:|
| page_001_002 | 13.8171 | 24.8059 |
| page_002_003 | 10.0260 | 28.0044 |
| page_003_004 | 12.6508 | 28.5559 |
| page_004_005 | 13.2306 | 22.5030 |
| page_005_007 | 14.4635 | 30.7807 |
| **Mean** | **12.84** | **26.93** |

PaddleOCR was about 2.10× faster by mean per-page time in this single run. No repeated trials, warm-up separation, memory readings, or confidence calibration were supplied, so this is reconnaissance rather than a stable performance benchmark.

### Qualitative observations

- Both engines returned the same region count on the first four pages (9, 5, 12, and 11 respectively).
- On `page_005_007`, PaddleOCR returned 21 regions and EasyOCR 38. The EasyOCR summary contains many fragmented/low-confidence strings; the PaddleOCR summary is more coherent overall but also includes malformed text and stray non-English characters.
- PaddleOCR's displayed confidence values are often very high even where the transcription appears wrong. Confidence must not be treated as calibrated correctness or used as the only QA gate.
- Confidence values from different providers are not directly comparable without calibration.
- These observations do not establish CER/WER, recall, precision, or a final engine winner. The original page images and human-verified reference text are still needed for those measures; the images must remain outside the public repository.

### Provisional decision

Keep PaddleOCR PP-OCRv6 as the first candidate for the next English test because of its speed and more coherent output in this sample. Keep EasyOCR as an independent comparison/fallback candidate. Do not remove either engine or call this a final selection.

### Integration hardening

The earlier audit identified that the callable OCR adapter used the image filename stem as `page_id`, which can differ from a manifest-generated ID and break persistence/resume matching. The adapter now accepts an explicit keyword-only `page_id`; the filename stem remains the fallback for existing callers. Contract tests cover explicit IDs, fallback behavior, and blank-ID rejection.

### Pending notebook comparison

The owner plans to provide earlier OCR, stitching, and supporting notebooks for review. They have not yet been received or audited. See `docs/LEGACY_NOTEBOOK_REVIEW_PROTOCOL.md` for the non-destructive intake and comparison rules.
