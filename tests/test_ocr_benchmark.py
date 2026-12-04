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
        self.assertEqual(result["reading_order"]["pairwise_accuracy"], 1.0)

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

    def test_matching_maximizes_valid_pairs_not_greedy_iou(self):
        reference = {
            "regions": [
                {"text": "A", "bbox": [0, 0, 100, 100]},
                {"text": "B", "bbox": [35, 0, 135, 100]},
            ]
        }
        prediction = {
            "regions": [
                {"text": "A1", "bbox": [5, 0, 105, 100]},
                {"text": "A2", "bbox": [0, 0, 60, 100]},
            ]
        }
        result = evaluate_page(reference, prediction, iou_threshold=0.5)
        self.assertEqual(result["region_detection"]["true_positive"], 2)
        self.assertEqual(result["region_detection"]["f1"], 1.0)
        self.assertEqual(
            result["region_detection"]["matching"],
            "maximum_cardinality_augmenting_paths",
        )

    def test_reading_order_reports_reversed_matched_regions(self):
        prediction = {
            "regions": [
                {"text": "Watch out.", "bbox": [0, 50, 100, 90]},
                {"text": "Hello there!", "bbox": [0, 0, 100, 40]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        order = result["reading_order"]
        self.assertEqual(order["matched_region_pairs"], 1)
        self.assertEqual(order["concordant_pairs"], 0)
        self.assertEqual(order["discordant_pairs"], 1)
        self.assertEqual(order["pairwise_accuracy"], 0.0)

    def test_reading_order_is_undefined_with_fewer_than_two_matches(self):
        prediction = {
            "regions": [
                {"text": "Hello there!", "bbox": [0, 0, 100, 40]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        self.assertIsNone(result["reading_order"]["pairwise_accuracy"])

    def test_non_finite_and_degenerate_boxes_are_unmatched(self):
        prediction = {
            "regions": [
                {"text": "bad-nan", "bbox": [0, 0, float("nan"), 40]},
                {"text": "bad-inf", "bbox": [0, 0, float("inf"), 40]},
                {"text": "degenerate", "bbox": [10, 10, 10, 20]},
            ]
        }
        result = evaluate_page(self.reference, prediction)
        self.assertEqual(result["region_detection"]["true_positive"], 0)
        self.assertEqual(result["region_detection"]["false_positive"], 3)
        self.assertEqual(result["region_detection"]["false_negative"], 2)


if __name__ == "__main__":
    unittest.main()
