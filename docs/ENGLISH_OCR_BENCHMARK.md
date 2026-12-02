# English OCR Benchmark — Protocol v0.1

## Purpose

Compare OCR candidates on the same English-translated comic pages using reproducible inputs, manually checked ground truth, and a common report format. The benchmark must not select a model based on reputation or a single attractive sample.

## Current status

- Harness and metric contract: implemented in the repository.
- Real page samples and human reference annotations: **not yet supplied**.
- OCR engines compared: **none yet**.
- Accuracy or speed claims: **none**. Synthetic unit fixtures validate metric code only; they are not OCR benchmark results.

## Input convention

One page annotation is UTF-8 JSON:

```json
{
  "page_id": "seriesA-chapter001-page0001",
  "image": "private-dataset/seriesA/page0001.png",
  "language": "en",
  "image_width": 800,
  "image_height": 1200,
  "regions": [
    {
      "text_id": "r001",
      "text": "The exact visible English text!",
      "bbox": [120, 140, 410, 225],
      "reading_order": 1,
      "region_type": "speech_bubble"
    }
  ]
}
```

Rules:
- Transcribe exactly what is visibly printed; preserve punctuation, capitalization, spelling, and line/reading order.
- Do not silently correct grammar or spelling.
- Include speech bubbles, narration boxes, signs, and meaningful sound effects; label their `region_type`.
- Use pixel coordinates in the original image. `bbox` is `[x_min, y_min, x_max, y_max]`.
- Keep source image and annotations private/local; never commit copyrighted page images or personal files to this public repository.
- Record uncertain or partly obscured text explicitly in annotation notes; do not guess silently.

## Prediction input

Use the JSON output of `OCRPageResult.to_dict()`, containing `page_id`, `image`, `engine`, and `regions`. Each region should contain `text` and either `bbox` or `polygon`; optional confidence and language are retained for later analysis.

## Run the evaluator

From the repository root:

```bash
PYTHONPATH=src python -m manhwa_pipeline.ocr.benchmark \
  --reference path/to/reference.json \
  --prediction path/to/prediction.json \
  --output path/to/report.json
```

## Metrics and interpretation

- **CER** (Character Error Rate): edit distance over concatenated page text, divided by reference character count. Whitespace and letter case are ignored; punctuation is preserved.
- **WER** (Word Error Rate): whitespace-tokenized edit distance, case-insensitive; punctuation remains attached to tokens.
- **Region precision / recall / F1**: maximum-cardinality one-to-one matching over axis-aligned bounding-box IoU candidates (default threshold 0.50). This avoids a greedy assignment undercounting valid matches; it does not assess polygon shape or globally maximize total IoU.
- **Reading-order pairwise accuracy**: among geometrically matched regions, compare the relative order of every matched pair. It is undefined when fewer than two regions match; omissions and extra detections remain separate detection metrics.
- **Exact page text**: whether the concatenated OCR text exactly matches the reference after CER normalization.
- Keep both reference and prediction regions in human-verified reading order for page-level text metrics.

Do not collapse all quality into one score. Review omissions, substitutions, false detections, reading order, stylized fonts, sound effects, and confidence separately. The reading-order metric only evaluates pairs that were geometrically matched; it cannot score the ordering of missed regions. A candidate with lower CER but missed bubbles may still be unsuitable.

## Fair comparison procedure

1. Freeze a small representative English page set and its reference annotations.
2. Run every candidate on identical original images, with documented preprocessing and model settings.
3. Record model/version, runtime environment, CPU/GPU, preprocessing, language setting, elapsed time, memory if available, and failures.
4. Save raw provider output as well as normalized output and metric report.
5. Do not tune one engine on the test pages while leaving others untuned; document any tuning split.
6. Review every page manually. Add hard examples: stylized fonts, small text, rotated text, overlapping art, long vertical pages, sound effects, and low contrast.
7. Only after a stable English baseline, add Korean, Chinese (Simplified/Traditional as relevant), and Japanese regression sets.

## Next gate

First run the private Colab notebook on 3–5 representative English-translated pages to capture real PaddleOCR PP-OCRv6 and EasyOCR outputs on identical images. The notebook and Android instructions are documented in `docs/PRIVATE_COLAB_OCR_TRIAL.md`. Its export excludes source images. Then create a manually verified annotation for at least one page and calculate CER/WER and region metrics. No engine is selected before those results exist.


## Initial candidate shortlist (research only; not a model selection)

The first fair comparison should use two independently runnable OCR pipelines on the same page:

1. **PaddleOCR PP-OCRv6** — first candidate. Official documentation describes tiny/small/medium tiers and one 50-language model covering English, Chinese, Japanese, and 46 Latin-script languages. The vendor reports gains over PP-OCRv5, but those figures are not comic-page benchmark results and must not be treated as our expected accuracy. Korean is not listed among the PP-OCRv6 50 languages in the overview; Korean support should be tested separately through an appropriate Korean-capable model (for example, the PP-OCRv5 Korean mobile recognizer) or another provider.
   - Official overview: https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/index.en.md
   - Current pipeline guide: https://www.paddleocr.ai/main/en/version3.x/pipeline_usage/OCR.html

2. **EasyOCR** — independent baseline/fallback candidate. Its official repository documents 80+ languages, text boxes plus recognized text and confidence, and CPU-only operation through `gpu=False`. It uses a different recognition/detection stack, making it a useful comparison rather than a second Paddle configuration. Its older release cadence and resource footprint should be checked during setup and runtime measurements.
   - Official repository: https://github.com/JaidedAI/EasyOCR

**Comic-specific research lead, not a benchmark engine:** [ComiQ](https://github.com/StoneSteel27/ComiQ) combines PP-OCRv6 or EasyOCR with a vision-language stage for grouping fragmented detections into bubbles and cleaning recognition output. This is relevant to later bubble reconstruction, but it adds extra dependencies and a vision-model endpoint; do not adopt it as a core dependency before auditing its requirements, privacy implications, and whether its correction stage masks raw OCR errors.

The initial experiment should compare PP-OCRv6 and EasyOCR raw outputs first, with identical page images and no LLM correction. A later cascade experiment can add bubble grouping or vision-based correction as a separate stage so gains and failure modes remain attributable.
