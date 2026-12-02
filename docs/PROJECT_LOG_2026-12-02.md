# Project Log — 2026-12-02

## Repository checkpoint

- Repository: `dromergadeer-maker/manhwa-translation-project`
- Working branch: `project-revival`
- Parent commit inspected before this change: `409a807aeae625cb6da3f229ce4d2d165bc85273`
- Default branch: `main` (unchanged)
- Original large legacy files were left untouched.

## Engineering change: OCR evaluation matching

The prior evaluator used greedy highest-IoU-first assignment. This can produce a lower true-positive count than the best valid one-to-one assignment when a prediction overlaps two reference boxes and another prediction can only match the first reference. That distorts detection precision/recall/F1.

The evaluator now uses an augmenting-path bipartite matcher to maximize the number of valid matches above the configured IoU threshold. Candidate edges are visited in descending IoU order for deterministic local preference. This maximizes match count, not the global sum of IoU values; the distinction is explicit in the report and documentation.

## Engineering change: reading order

Added pairwise reading-order accuracy over geometrically matched reference/prediction regions:

- matched pair is concordant if its relative order is preserved;
- discordant if the order is reversed;
- undefined when fewer than two regions match;
- missed/extra detections remain measured separately.

This avoids hiding reading-order failures inside page-level CER/WER.

## Verification

- Eight focused OCR benchmark tests passed locally, including:
  - perfect baseline;
  - missing and extra regions;
  - polygon-to-bbox handling;
  - case/whitespace normalization;
  - invalid IoU threshold;
  - a constructed case where greedy matching undercounts true positives;
  - reversed reading order;
  - fewer than two matched regions.
- GitHub Actions CI run [46933422531](https://github.com/dromergadeer-maker/manhwa-translation-project/actions/runs/46933422531) completed successfully on this commit. The job log confirms **17 tests passed**.

## Boundaries and next work

- No real OCR accuracy result is added; manual ground truth is still missing.
- No user notebook export was present in this run, so the notebook review remains pending.
- No private chapter images, raw OCR JSON, API keys, or credentials are committed.
- Next validation: inspect the user's prior OCR/stitching notebooks when supplied, then annotate `page_001_002` privately and calculate CER/WER, detection metrics, and reading-order accuracy for PaddleOCR and EasyOCR.
