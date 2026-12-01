"""Dependency-free contract tests for OCR result normalization."""
import tempfile
import unittest
from pathlib import Path

from manhwa_pipeline.ocr import CallableOCRAdapter, normalize_ocr_output


class OCRNormalizationTests(unittest.TestCase):
    def test_normalizes_paddleocr_2x_nested_output(self):
        raw = [[
            [[[10, 20], [110, 20], [110, 55], [10, 55]], ("안녕하세요", 0.97)],
            [[[15, 70], [130, 70], [130, 100], [15, 100]], ("你好", 0.91)],
        ]]
        result = normalize_ocr_output(
            raw, page_id="page_1", image="page_1.png", engine="paddle"
        )
        self.assertEqual([r.text for r in result.regions], ["안녕하세요", "你好"])
        self.assertAlmostEqual(result.regions[0].confidence, 0.97)
        self.assertEqual(result.regions[0].bbox, (10.0, 20.0, 110.0, 55.0))

    def test_normalizes_provider_neutral_records(self):
        result = normalize_ocr_output(
            [{"text": "测试", "bbox": [1, 2, 8, 9], "score": "0.8", "lang": "zh"}],
            page_id="p", image="p.jpg", engine="test",
        )
        region = result.regions[0]
        self.assertEqual(region.text, "测试")
        self.assertEqual(region.polygon, ((1.0, 2.0), (8.0, 2.0), (8.0, 9.0), (1.0, 9.0)))
        self.assertEqual(region.language, "zh")

    def test_normalizes_paddle_prediction_dictionary(self):
        result = normalize_ocr_output(
            {"rec_texts": ["문장"], "rec_scores": [0.88],
             "dt_polys": [[[0, 0], [20, 0], [20, 10], [0, 10]]]},
            page_id="p", image="p.png", engine="paddle",
        )
        self.assertEqual(result.regions[0].text, "문장")
        self.assertAlmostEqual(result.regions[0].confidence, 0.88)

    def test_missing_confidence_stays_unknown(self):
        result = normalize_ocr_output(
            [{"text": "text"}], page_id="p", image="p.png", engine="test"
        )
        self.assertIsNone(result.regions[0].confidence)

    def test_empty_output_is_a_valid_empty_page(self):
        result = normalize_ocr_output(
            [], page_id="p", image="p.png", engine="test"
        )
        self.assertEqual(result.regions, ())
        self.assertEqual(result.status, "completed")

    def test_unsupported_record_fails_loudly(self):
        with self.assertRaises(ValueError):
            normalize_ocr_output(
                [42], page_id="p", image="p.png", engine="test"
            )

    def test_callable_adapter_uses_explicit_manifest_page_id(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "upload_name.png"
            image_path.write_bytes(b"test fixture")
            adapter = CallableOCRAdapter(
                lambda _: [{"text": "hello"}],
                engine_name="fake",
            )
            result = adapter.recognize(image_path, page_id="manifest-page-0007")
        self.assertEqual(result.page_id, "manifest-page-0007")

    def test_callable_adapter_keeps_filename_stem_as_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "page_0008.png"
            image_path.write_bytes(b"test fixture")
            adapter = CallableOCRAdapter(
                lambda _: [{"text": "hello"}],
                engine_name="fake",
            )
            result = adapter.recognize(image_path)
        self.assertEqual(result.page_id, "page_0008")

    def test_callable_adapter_rejects_blank_manifest_page_id(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "page.png"
            image_path.write_bytes(b"test fixture")
            adapter = CallableOCRAdapter(
                lambda _: [{"text": "hello"}],
                engine_name="fake",
            )
            with self.assertRaises(ValueError):
                adapter.recognize(image_path, page_id="   ")


if __name__ == "__main__":
    unittest.main()
