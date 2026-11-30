# Engineering Audit — 2026-11-30

## Scope and preservation check

Audited the `project-revival` branch of `dromergadeer-maker/manhwa-translation-project`.

- Default branch remains `main`; no changes were made to it.
- The legacy files remain present and unchanged in this milestone:
  - `Untitled0.ipynb.txt` — 824,834 bytes; blob SHA `fa813dbf338e388e4f3297200fa8315955200936`.
  - `all_my_code (1).txt` — 502,166 bytes; blob SHA `73333d7683433e3a00bd1aeb43e37759c6ceb65d`.
- The notebook parses as valid JSON and contains 334 cells: 333 code cells and one Markdown cell. No code cell has an execution count or saved output. This is a structural inspection, not an end-to-end runtime test.
- The branch inventory currently contains the two legacy files plus project documentation and the new OCR foundation files.

## Confirmed OCR findings in the legacy notebook

1. **Language mismatch:** the concrete PaddleOCR setup uses `PaddleOCR(lang="en", use_angle_cls=True)`, while the project configuration advertises Korean (`ko`) and Chinese (`zh`). This concrete setup is not a valid Korean/Chinese benchmark configuration.
2. **Page identity / resume risk:** the input manifest assigns IDs such as `page_00001`, but the legacy OCR adapter derives `OCRResult.page_id` from `image_path.stem`. The persistence and resume functions look up results by the manifest page ID. If the image filename stem differs from the generated manifest ID, completed work can be saved under a different name and then missed by resume checks.
3. **Confidence validation gap:** the legacy result validator checks the outer result type, page ID presence, and that `texts` is a list; it does not validate each record, bounding geometry, or confidence range.
4. **Adapter coupling:** the old notebook contains useful adapter points, but the provider-specific PaddleOCR initialization and output conversion are embedded in notebook cells. There is no isolated, dependency-light OCR package yet.

These are code-inspection findings; they have not yet been demonstrated against a real manhwa page.

## Implemented in this milestone

Added a separate, standard-library-only OCR normalization foundation:

- `src/manhwa_pipeline/ocr/normalization.py`
  - canonical `OCRRegion` and `OCRPageResult` structures;
  - optional confidence (unknown remains `None`, not fabricated as zero);
  - polygon geometry and derived bounding boxes;
  - normalization for record dictionaries, PaddleOCR 2.x nested output, and Paddle prediction dictionaries;
  - callable adapter with dependency injection, without importing or initializing a vendor SDK.
- `src/manhwa_pipeline/ocr/__init__.py` — public package exports.
- `tests/test_ocr_normalization.py` — six contract tests including Korean and Chinese text, geometry, Paddle formats, missing confidence, empty output, and invalid records.
- `.github/workflows/python-tests.yml` — runs the standard-library unit tests on pushes to the revival/feature branches and pull requests targeting the revival branch.

The GitHub Actions run for commit `16b117883ce633a27cc91888bba79e419facb37d` completed with **success**. This validates the new normalization contract tests only; it does not validate OCR model accuracy or the legacy notebook end to end.

## Next engineering steps

1. Add explicit page-ID propagation so persisted OCR output always uses the manifest ID, not a filename-derived guess.
2. Build language-aware Korean and Chinese OCR adapters behind the new provider-neutral contract.
3. Run a reproducible benchmark on one representative Korean or Chinese manhwa page, then compare a second engine on the exact same image and manually checked reference text.
4. Only after benchmark evidence, choose the OCR engine/runtime path. Do not install heavyweight OCR packages into the mobile app or the lightweight core package.
5. Integrate the proven adapter into the legacy pipeline through a narrow bridge, preserving the original notebook.

## Safety

No legacy file was edited or deleted. No secret, chapter image, or API key was added. No changes were made to `main`.


## Language-priority clarification (owner, 2026-11-30)

The normal input is expected to be an **English-translated edition** of Korean manhwa, Chinese manhua, or Japanese manga. The OCR and translation architecture must therefore be English-first, not original-language-first:

- English OCR is the primary production path and first benchmark target.
- Korean, Chinese (Simplified/Traditional where relevant), and Japanese remain supported secondary paths for untranslated pages or alternate editions.
- Detect the actual language present in the page or text region; do not assume it from the work's origin.
- Default translation direction: English → Arabic. Preserve configurable routes for other source languages.
- Store source image, original OCR text, detected language, geometry, confidence, and provider metadata so downstream translation and QA can audit the result.

This clarification supersedes the earlier suggestion to use a Korean/Chinese page as the first OCR benchmark. The benchmark should start with an English-translated page; multilingual tests follow once representative samples are available.

The existing audit finding about the legacy PaddleOCR setup being hard-coded to `lang="en"` remains a configuration/adapter coupling issue, but English being the primary input language is now intentional. The implementation must still make language selection explicit and configurable rather than silently hard-coding English for every page.


## English OCR benchmark harness (2026-11-30)

Added a dependency-free evaluator at `src/manhwa_pipeline/ocr/benchmark.py`, tests at `tests/test_ocr_benchmark.py`, and protocol at `docs/ENGLISH_OCR_BENCHMARK.md`.

The evaluator currently reports:
- CER and WER over page text in the supplied reading order.
- Region detection precision, recall, and F1 using greedy one-to-one axis-aligned bounding-box IoU matching (configurable threshold; default 0.50).
- Exact normalized page-text match.
- Per-match IoU details and region counts.

Limitations are explicit: bbox IoU is an initial geometry proxy, not polygon IoU; text metrics depend on the supplied region order; confidence calibration, reading-order accuracy as a separate metric, speed, memory, and cost are not yet measured by this harness.

Five benchmark unit tests and six existing normalization tests pass in the latest verified GitHub Actions run `46450612819` (success, commit `d54c4499507289343520e394ee746ae79fa8106e`). An earlier CI run caught a whitespace-normalization bug before it was corrected; the corrected commit passed.

No real comic image has been benchmarked, no OCR candidate has been compared, and no OCR engine has been selected. Next gate: obtain a representative English page, create manually checked annotations, and compare at least two candidate engines on identical inputs.
