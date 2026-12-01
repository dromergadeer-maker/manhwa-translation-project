# Legacy Notebook Review Protocol

## Purpose

Review the owner's earlier OCR, stitching, image-processing, translation, and other useful notebooks as prior experimental evidence. The goal is to recover working ideas and diagnose past failures without blindly copying old code into the revived pipeline.

## Intake and privacy

- Keep original notebooks as supplied during the first review; do not edit or overwrite them.
- Review them in the conversation or another private workspace first. Do not upload them to this public repository by default.
- Before any code or notebook is copied into the repository, inspect for API keys, tokens, credentials, personal paths, private chapter images, embedded image data, copyrighted page text, and large saved outputs.
- Never publish credentials or private page assets. Remove outputs or secrets only from a derived, sanitized copy; preserve the owner's original.
- A notebook's saved output is evidence of a prior run, but it does not by itself prove the entire notebook ran successfully from a clean runtime.

## Required audit for each notebook

Record:

1. Notebook name, format/version, cell count, and whether cells have saved execution counts/outputs.
2. Intended stage: input, image preprocessing, stitching, OCR detection/recognition, reading order, translation, typesetting, inpainting, export, or utility.
3. Inputs and outputs, including expected image dimensions, color mode, coordinate convention, page identity, and file naming.
4. Libraries, exact versions where available, model names/weights, language settings, runtime (CPU/GPU), and external services.
5. Execution evidence: which cells actually ran, errors, warnings, runtime, and whether outputs are reproducible.
6. Quality evidence: known good/bad examples, manual corrections, omissions, false detections, ordering errors, and any reference annotations.
7. Resource profile: setup time, model download size, RAM/VRAM, per-page time, and network dependency when recorded.
8. Reusable components, hidden assumptions, security/privacy risks, and unresolved defects.

## Comparison against the current project

For every candidate idea, classify it as:

- **Reuse candidate:** isolated, understandable, licensed/usable, and compatible with current contracts.
- **Needs adaptation:** useful logic but coupled to old paths, notebook globals, provider-specific output, or inconsistent geometry.
- **Experiment lead:** plausible but not yet supported by reproducible evidence.
- **Do not adopt:** unsafe, unmaintained, unlicensed, unrepeatable, or demonstrably lower quality for the target task.

Compare OCR on the same English page first. Keep Korean, Chinese (Simplified/Traditional), and Japanese as secondary language-specific validation paths. Detect the actual language on each page/region rather than inferring it from the work's country.

For stitching, compare coordinate systems, overlap strategy, seam handling, page order, duplicate/omitted content, and whether the output preserves original resolution. Do not treat a visually plausible composite as proof that no pixels or panels were lost.

## Promotion into the repository

- Never replace the legacy source notebooks or large original code files.
- Extract a small reusable module into `src/` only after understanding its inputs/outputs and adding tests.
- Keep experiments and adapters isolated from the UI and provider SDKs.
- Add a provenance note linking the derived module to the notebook and cell range, without copying private assets.
- Run the project test suite and record the exact result. Do not claim a component is validated if only static inspection was performed.
