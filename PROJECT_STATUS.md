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

Select components through representative Korean and Chinese manhwa tests. Compare accuracy, coverage, consistency, speed, cost, reliability, and compatibility. Keep benchmark inputs and results so decisions can be revisited.

## Current milestone

### Milestone 0 — Project revival and first measurable test

Status: **In progress**

Completed:
- Confirmed the intended direction and non-destructive development approach with the project owner.
- Created branch `project-revival` from `main` on 2026-11-30.
- This status document is being added on the revival branch only.

Not yet completed:
- A fresh repository-wide inventory and preservation check.
- A verified, reproducible OCR test on a representative Korean or Chinese manhwa page.
- A comparison against at least one alternative OCR engine.
- A recorded decision about the best OCR path for the next stage.

## Immediate next action

Run a small OCR benchmark on **one representative page** (preferably a page with several speech bubbles and clear Korean or Chinese text):

1. Keep the original page unchanged.
2. Run the first OCR candidate and save its raw output.
3. Compare detected text and regions against a manually checked reference transcription.
4. Run a second candidate on the same page when practical.
5. Record omissions, substitutions, region detection quality, runtime, setup issues, and the next action.

Do not build a large new framework before this experiment produces evidence.

## Progress log

### 2026-11-30
- Established the revival principles and architecture direction from the owner's stated requirements.
- Created `project-revival` from `main`; no changes to `main` were intended.
- Added this status record as the first project-revival milestone artifact.
- Next: obtain one representative Korean or Chinese manhwa page and conduct the first OCR comparison.

## Change safety

This branch is for inspection, documentation, experiments, and isolated improvements. Preserve the original notebook and code files. Before any future destructive change, migration, deletion, overwrite, or change to `main`, obtain explicit approval from the project owner.