# Project Status — Manhwa Translation Project

Last updated: 2026-12-02

## Project goal

Revive and develop the existing comic translation work into a high-quality, highly automated translation application, with Korean and Chinese manhwa as primary targets (while keeping the architecture extensible to manga and other comic formats).

The intended workflow is: provide a chapter once, process it through the pipeline, review only uncertain cases when needed, and export a reliable Arabic CBZ.

## Working principles

- Preserve all original code, notebooks, files, and ideas. Do not delete or overwrite legacy work as part of revival.
- Develop on separate branches. The original `main` branch is the protected reference point; do not modify it without explicit approval.
- Prefer small, demonstrable milestones over long planning phases.
- Prioritize output quality, then optimize speed and cost.
- Automate routine work; request human review only for uncertain or consequential cases.
- Keep source images, intermediate results, confidence scores, decision provenance, and correction history.
- Do not generalize a correction from one work to every other work without classifying and validating it.
- Never commit API keys, credentials, private chapter images, or other secrets to the repository.

## Product and architecture direction

- Mobile-first web application / PWA as the initial interface, since development and use may happen from Android.
- Python processing core with a service/API layer (FastAPI is a candidate, not yet a finalized implementation).
- Hybrid execution: cloud processing as the primary path, with a local runtime as a later optional capability.
- A resource-aware router should choose local or cloud execution according to hardware, model requirements, connectivity, quality, speed, and cost.
- Keep the processing engine separate from the user interface.
- Candidate supporting components include job orchestration, background workers, checkpoints, storage, resource/model routing, quality assurance, and failure recovery. These are architectural directions, not claims that these services already exist.

## Knowledge and consistency

Use two levels of translation knowledge:

1. Global knowledge: general language knowledge, reusable terminology candidates, and linguistic rules.
2. Work-specific knowledge: each title's glossary, character database, character memory, dialogue history, translation memory, style decisions, and correction history.

Work-specific character identities and terminology must not leak between unrelated titles. Each stored decision should retain its source, scope, confidence, and whether it came from a human or an automated process. Context and the current scene must be able to expose conflicts with previously stored terminology rather than blindly applying it.

## Existing work — known inventory

The existing repository has previously been inspected and reported to contain:

- `Untitled0.ipynb.txt` — approximately 825 KB; notebook title inside the code: **Hybrid Comic Arabic Translation Pipeline — V1.0.0**.
- `all_my_code (1).txt` — approximately 502 KB.
- The main notebook was reported to contain roughly 334 cells, with sections covering configuration and input handling, OCR interfaces and processing, a canonical comic data model, panel/bubble detection and reading order, character detection and attribution, context and translation, Arabic typesetting, inpainting/rendering, and CBZ output/validation.

Important limitation: this is an inventory based on prior inspection, not a fresh full execution audit. The notebook cells were previously reported as unexecuted (null execution counts and no outputs). Some components may be interfaces or integration points rather than complete implementations. Therefore, no claim is made here that the full pipeline currently runs end to end.

Other related work has been mentioned separately (including a stitching notebook and other repositories). Keep those projects distinct until their contents and intended integration are deliberately reviewed. Automatic sorting is a future idea, not a confirmed existing feature.

## Technology selection policy

OCR, text detection, segmentation, translation, inpainting, and rendering tools are candidates until tested. Names previously considered include PaddleOCR, HunyuanOCR, LaMa Manga, and Bear; none is approved solely because it is new or popular.

Select components through representative English-translated comic tests first, then Korean, Chinese, and Japanese regression tests. Compare accuracy, coverage, consistency, speed, cost, reliability, and compatibility. Keep benchmark inputs and results so decisions can be revisited.

## Current milestone

### Milestone 0 — Project revival and first measurable test

Status: **In progress — OCR normalization, English benchmark harness, and CI checks added**

Completed:
- Confirmed the intended direction and non-destructive development approach with the project owner.
- Created branch `project-revival` from `main` on 2026-11-30.
- This status document is being added on the revival branch only.

Completed in the 2026-11-30 engineering audit:
- Re-checked the repository tree and confirmed the two legacy source files remain present and unchanged.
- Parsed the legacy notebook JSON: 334 cells, with no executed code-cell outputs saved.
- Inspected the OCR path and documented confirmed language-configuration and page-ID/resume risks in `docs/ENGINEERING_AUDIT_2026-11-30.md`.
- Added a standard-library OCR normalization package and provider-neutral contracts.
- Added a dependency-free benchmark evaluator for CER, WER, region precision/recall/F1 using bounding-box IoU, and exact page-text comparison.
- Added a manual annotation protocol and benchmark CLI; five new benchmark tests plus the six existing OCR normalization tests pass in GitHub Actions.
- Latest verified CI run: [46450612819](https://github.com/dromergadeer-maker/manhwa-translation-project/actions/runs/46450612819) — success on commit `d54c4499507289343520e394ee746ae79fa8106e`.

Completed since the initial audit:
- Ran the private Colab trial on five English-translated comic pages using PaddleOCR PP-OCRv6 and EasyOCR on identical inputs.
- All 10 engine-page runs completed; no run failed.
- Captured raw OCR text, region counts, confidence values, and per-page elapsed time. The text-only baseline and limitations are recorded in `docs/PRIVATE_OCR_BASELINE_2026-12-01.md`.
- Added an explicit manifest `page_id` override to `CallableOCRAdapter`, with tests, so a temporary upload filename cannot silently replace the stable page identity.

Still not completed:
- Manually verified ground-truth text and region annotations; therefore CER/WER and detection accuracy remain unmeasured.
- Review of the owner's earlier OCR, stitching, and supporting notebooks; those notebooks have not yet been supplied for inspection.
- A final OCR engine selection. PaddleOCR is only the current first candidate, not an approved winner.
- Representative Korean, Chinese (Simplified/Traditional), and Japanese regression tests.

## Language strategy (owner clarification — 2026-11-30)

The usual input is an **English-translated edition** of a Korean manhwa, Chinese manhua, or Japanese manga. Therefore:

- **English OCR is the primary path and first benchmark priority.**
- Korean, Chinese (Simplified/Traditional as relevant), and Japanese remain supported secondary source-language paths for pages without an English edition.
- Detect the language actually present on each page/region; never infer page language solely from the work's country or original language.
- The default translation direction is English → Arabic. Other detected source languages must remain available as alternate routes.
- Keep the original image and OCR text, detected language, geometry, confidence, and provider metadata for traceability.

This changes implementation and benchmarking priorities; it does not remove multilingual support.

## Immediate next action

Convert the first reconnaissance run into a measured baseline:

1. Create manually verified ground truth for `page_001_002`, preserving every visible text region and reading order.
2. Run the benchmark evaluator against both saved engine outputs; report CER, WER, region precision/recall/F1, and exact omissions/substitutions.
3. Keep `page_005_007` as a hard-case page for dense/small text and false-detection review.
4. Review the owner's earlier OCR, stitching, and supporting notebooks when supplied. Keep source notebooks private during intake; extract only audited, reusable components into the public repository.
5. After the English path is measured, add Korean, Chinese (Simplified/Traditional), and Japanese regression samples.
## Session hand-off record

See [`docs/PROJECT_LOG_2026-11-30.md`](docs/PROJECT_LOG_2026-11-30.md) for the durable session log, confirmed language strategy, commit references, current limitations, automation state, and next task.

## Progress log

### 2026-11-30
- Established the revival principles and architecture direction from the owner's stated requirements.
- Added `src/manhwa_pipeline/ocr/benchmark.py`, `tests/test_ocr_benchmark.py`, and `docs/ENGLISH_OCR_BENCHMARK.md`.
- The benchmark harness reports CER/WER, region detection precision/recall/F1 at a configurable bbox-IoU threshold, and exact normalized page text. It is dependency-free and has no real OCR benchmark data yet.
- CI initially caught a whitespace-normalization defect in the evaluator; it was corrected and the latest CI run passed all 11 tests.
- Created `project-revival` from `main`; no changes to `main` were intended.
- Added the initial status record.
- Audited the legacy notebook and documented confirmed OCR integration risks.
- Added a dependency-light OCR normalization package and six contract tests.
- Added GitHub Actions CI; the test run completed successfully.
- Preserved both original code files without modification.
- Next: fix manifest page-ID propagation in the integration bridge, then benchmark English OCR on a representative translated page. Keep Korean, Chinese, and Japanese as secondary language paths.

## Change safety

This branch is for inspection, documentation, experiments, and isolated improvements. Preserve the original notebook and code files. Before any future destructive change, migration, deletion, overwrite, or change to `main`, obtain explicit approval from the project owner.

## Private Colab experiment path (2026-11-30)

- Added `experiments/colab/English_Comic_OCR_Private_Benchmark_v0_1.ipynb` for mobile-friendly execution in Google Colab.
- Added `docs/PRIVATE_COLAB_OCR_TRIAL.md` with Android steps and privacy boundaries.
- The notebook runs PaddleOCR PP-OCRv6 and EasyOCR on the same uploaded English pages in CPU mode, records text/geometry/confidence/timing/environment, and exports a ZIP that deliberately excludes source images.
- Colab is a Google-hosted runtime, not local processing. Images are not committed to GitHub or sent to ChatGPT by this workflow.
- The first run is a real-engine reconnaissance test, not an accuracy benchmark: human-verified ground truth is still required for CER/WER and region precision/recall/F1.


## Progress log — 2026-12-01

- Completed a private English OCR reconnaissance run on five pages: 10/10 engine-page runs succeeded, with no failures.
- Mean reported page time: PaddleOCR PP-OCRv6 12.84 s; EasyOCR 26.93 s (about 2.10× slower in this run). These are descriptive timings, not a controlled latency benchmark.
- Region counts were equal on four pages; the dense `page_005_007` differed substantially (21 PaddleOCR regions vs 38 EasyOCR regions). Without ground truth, neither count can be called correct.
- OCR accuracy remains unmeasured until a human reference annotation is prepared.
- Added explicit manifest page-ID propagation to the provider-neutral callable adapter; filename stem remains a backward-compatible fallback.
- Added an intake protocol for reviewing prior notebooks without publishing private images, outputs, or secrets.


## Progress log — 2026-12-02

- Re-inspected the live `project-revival` branch before making changes. Its head was `409a807aeae625cb6da3f229ce4d2d165bc85273`; `main` remains the repository default branch and was not changed.
- Reviewed the current OCR benchmark implementation and identified a metric weakness: greedy highest-IoU-first region matching can undercount true positives when one prediction is a strong candidate for two references but a second valid assignment exists.
- Replaced greedy assignment with a dependency-free augmenting-path matcher that maximizes the number of valid one-to-one matches above the IoU threshold. It prefers higher-IoU candidates locally but does not claim to maximize the global IoU sum.
- Added pairwise reading-order accuracy for geometrically matched regions, reported separately from transcription CER/WER and detection precision/recall/F1. The metric is undefined when fewer than two regions match.
- Added regression tests for the greedy-matching failure case, reversed reading order, and insufficient matched regions. Local isolated benchmark suite: 8 tests passed. Full repository CI is the final integration check for this commit.
- No real page annotation or prior user notebook was available in this run. OCR accuracy remains unmeasured; the private 5-page report is still reconnaissance only. No source images, raw page outputs, secrets, or legacy notebook files were added or modified.
- Next: use the user's private notebook exports for a code/evidence audit when supplied; meanwhile obtain manual ground truth for `page_001_002` and run the benchmark against both raw engine outputs.


## Progress log — 2026-12-04

- Re-inspected the live `project-revival` branch and the current OCR evaluator before editing. The branch already contains the five-page private reconnaissance summary and the updated maximum-cardinality region matcher / pairwise reading-order metric.
- Hardened benchmark geometry parsing: non-finite coordinates (NaN/Infinity), malformed coordinate lengths, and degenerate boxes are now rejected as unmatched detections rather than contaminating IoU calculations.
- Added a regression test covering NaN, Infinity, and zero-area boxes.
- The first CI run exposed an accidental whitespace-normalization regression in the edit; inspected the failing log, corrected the regex, and pushed a follow-up fix.
- Final verified CI run: [47383517832](https://github.com/dromergadeer-maker/manhwa-translation-project/actions/runs/47383517832) — success on commit `d69325e6e7e9d0fb1398387bab003dfebde3e206`. The preceding run [47383261189](https://github.com/dromergadeer-maker/manhwa-translation-project/actions/runs/47383261189) failed one existing whitespace-normalization test and was corrected; do not treat it as a passing run.
- No user-owned OCR / stitching notebooks have yet been attached or made available for inspection in this run. No private images or notebook exports were committed.
- Next: audit the user's exported OCR and stitching notebooks as research artifacts, extract reusable ideas into isolated modules/tests, and prepare a small annotation helper/workflow for the five private OCR pages. English OCR and English→Arabic remain the primary implementation path; Korean, Chinese Simplified/Traditional, and Japanese remain secondary detected-language routes.
