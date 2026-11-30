# Private Colab OCR Trial — Quick Start

## Purpose

Run the first real English comic-page OCR comparison without uploading page images to ChatGPT or committing them to this repository.

Notebook: [English Comic OCR — Private Colab Benchmark v0.1](https://colab.research.google.com/github/dromergadeer-maker/manhwa-translation-project/blob/project-revival/experiments/colab/English_Comic_OCR_Private_Benchmark_v0_1.ipynb)

## User steps (Android-friendly)

1. Open the notebook link in Chrome. Sign in to Google if asked.
2. In Colab, choose **Connect**.
3. Run the cells from top to bottom using the play icon beside each cell.
4. When the upload cell opens, select 3–5 representative English-translated comic pages from your device.
5. Wait for both OCR engines to finish. First-time setup downloads libraries and model weights, so it can take several minutes.
6. At the end, download `english_ocr_results_no_images.zip`.
7. Bring that ZIP or its `readable_summary.txt` / `benchmark_summary.json` back to the project conversation. The archive contains OCR text, boxes, confidence, timings and environment information, **not the comic images**.

If the notebook stops on an installation/import error, copy the complete error text. Do not repeatedly reinstall packages or change versions manually; record the error so the environment can be fixed reproducibly.

## Privacy

- Images are uploaded into the temporary Colab runtime, not to GitHub and not to ChatGPT.
- Google Colab processes uploaded images on Google's infrastructure. Do not upload material unless you accept that.
- Do not mount Google Drive for this experiment.
- The output archive is designed to exclude original images.
- Runtime storage is temporary; disconnect/delete the runtime after the test if you want to clear its working files.

## What this first experiment does and does not prove

- Compares raw English OCR outputs from PaddleOCR PP-OCRv6 and EasyOCR on identical pages.
- Records text regions, text, confidence when provided, and per-page elapsed time.
- Captures failures and package/runtime versions.
- Does **not** calculate CER/WER or region precision/recall yet: those require manually verified ground-truth text and region annotations.
- Does **not** choose a winner automatically. Comic reading order, omitted bubbles, SFX, stylized lettering, and false detections still need review.

## Reproducibility

The notebook pins PaddlePaddle 3.2.0 (CPU), PaddleOCR 3.7.0 and EasyOCR 1.7.2 for this trial. Both engines run in CPU mode to keep the initial comparison on the same device path. A GPU comparison, if needed, will be a separate documented experiment rather than mixing hardware settings into this baseline.
