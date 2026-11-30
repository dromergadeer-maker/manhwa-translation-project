"""Tests for the dependency-free OCR benchmark metrics."""
import unittest

from manhwa_pipeline.ocr.benchmark import evaluate_page


class OCRBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.reference = {
            "page_id": "sample-001",
            "language": "en",
            "regions": [
                {"text": "Hello there!", "bbox": [0, 0, 100, 40]},
                {"text": "Watch out.", "bbox": [0, 50, 100, 90]},
            ],
        }

    def test_perfect_result_scores_one(self):
        prediction = {
            "engine": "fixture",
            "regions": [
                {"text": "Hello there!", "bbox": [0, 0, 100, 40]},
                {"text": "Watch out.", "bbox": [0, 50, 100, 90]},
            ],
        }
        result = evaluate_page(self.reference, prediction)
        self.assertEqual(result["region_detection"]["f1"], 1.0)
        self.assertEqual(result["transcription"]["cer"], 0.0)
        self.assertTrue(result["transcription"]["exact_page_text"])

    def test_detects_missing_and_extra_regions(self):
        prediction = {
            "regions": [
                {"text": "Hello there!", "bbox": [0, 0, 100, 40]},
                {"text": "Extra", "bbox": [120, 0, 180, 30]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        self.assertEqual(result["region_detection"]["true_positive"], 1)
        self.assertEqual(result["region_detection"]["false_positive"], 1)
        self.assertEqual(result["region_detection"]["false_negative"], 1)

    def test_bbox_can_be_derived_from_polygon(self):
        prediction = {
            "regions": [
                {"text": "Hello there!", "polygon": [[0, 0], [100, 0], [100, 40], [0, 40]]},
                {"text": "Watch out.", "bbox": [0, 50, 100, 90]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        self.assertEqual(result["region_detection"]["recall"], 1.0)

    def test_case_and_whitespace_do_not_affect_cer(self):
        prediction = {
            "regions": [
                {"text": "HELLO   there!", "bbox": [0, 0, 100, 40]},
                {"text": "Watch out.", "bbox": [0, 50, 100, 90]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        self.assertEqual(result["transcription"]["cer"], 0.0)

    def test_invalid_iou_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_page(self.reference, {"regions": []}, iou_threshold=1.5)


if __name__ == "__main__":
    unittest.main()
