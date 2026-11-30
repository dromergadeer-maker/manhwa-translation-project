# Project Status — Manhwa Translation Project

Last updated: 2026-11-30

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

Still not completed:
- A real page image and manually verified English ground-truth annotation.
- A comparison of at least two actual OCR engines on identical pages.
- A model selection decision based on measured results.

## Language strategy (owner clarification — 2026-11-30)

The usual input is an **English-translated edition** of a Korean manhwa, Chinese manhua, or Japanese manga. Therefore:

- **English OCR is the primary path and first benchmark priority.**
- Korean, Chinese (Simplified/Traditional as relevant), and Japanese remain supported secondary source-language paths for pages without an English edition.
- Detect the language actually present on each page/region; never infer page language solely from the work's country or original language.
- The default translation direction is English → Arabic. Other detected source languages must remain available as alternate routes.
- Keep the original image and OCR text, detected language, geometry, confidence, and provider metadata for traceability.

This changes implementation and benchmarking priorities; it does not remove multilingual support.

## Immediate next action

Obtain one representative English-translated manhwa/manga page, annotate it manually, then compare **PaddleOCR PP-OCRv6** and **EasyOCR** through the new evaluator on identical inputs (preferably a page with several speech bubbles, varied font sizes, stylized text, and sound effects). This is a research shortlist, not a preselected winner:

1. Keep the original page unchanged.
2. Run the first OCR candidate and save its raw output.
3. Compare detected text and regions against a manually checked English reference transcription.
4. Run a second candidate on the same page when practical.
5. Record omissions, substitutions, region detection quality, runtime, setup issues, and the next action.
6. After the English baseline, test Korean, Chinese, and Japanese on representative pages when available.

Do not build a large new framework before this experiment produces evidence.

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