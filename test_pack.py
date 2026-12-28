"""Integrity tests for the advanced challenge pack and reference answer keys.

The pack ships Playground-demo material for Sections 4-6 of the recording
script (documents, extraction prompts, ground-truth JSONs, PDF page renders).
These tests only check that the pack is complete and self-consistent; the
advanced document schemas are deliberately NOT part of the simple invoice
validator. All data is fictional. Run from the project root:

    uv run python -m unittest -v test_pack.py
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent
PACK = ROOT / "Patram_Advanced_Challenge_Pack"
REFERENCE = ROOT / "reference"

DOCUMENTS = {
    "01_dense_gst_invoice": ".png",
    "02_multipage_corporate_invoice": ".pdf",
    "03_hindi_english_invoice": ".png",
    "04_handwritten_style_invoice": ".png",
    "05_degraded_scan_invoice": ".png",
    "06_mixed_document_bundle": ".pdf",
    "07_discount_roundoff_mismatch": ".png",
    "08_obscured_invoice_missing_po": ".png",
    "09_electricity_utility_bill": ".pdf",
    "10_hospital_itemized_statement": ".pdf",
    "11_telecom_usage_bill": ".pdf",
}


class PackIntegrityTests(unittest.TestCase):
    def test_all_documents_present_with_expected_types(self) -> None:
        for basename, extension in DOCUMENTS.items():
            with self.subTest(document=basename):
                path = PACK / "documents" / f"{basename}{extension}"
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertGreater(path.stat().st_size, 0)

    def test_each_document_has_a_matching_extraction_prompt(self) -> None:
        for basename in DOCUMENTS:
            with self.subTest(document=basename):
                prompt = PACK / "prompts" / f"{basename}.txt"
                self.assertTrue(prompt.is_file(), f"missing {prompt}")
                self.assertGreater(len(prompt.read_text(encoding="utf-8").strip()), 50)

    def test_each_document_has_a_valid_ground_truth_json(self) -> None:
        for basename in DOCUMENTS:
            with self.subTest(document=basename):
                answer = PACK / "ground_truth" / f"{basename}.json"
                self.assertTrue(answer.is_file(), f"missing {answer}")
                data = json.loads(answer.read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)
                if basename == "06_mixed_document_bundle":
                    # Document-specific packet schema: per-document payloads.
                    self.assertIn("documents", data)
                else:
                    self.assertIn("missing_or_unreadable", data)

    def test_page_images_cover_every_pdf(self) -> None:
        for basename, extension in DOCUMENTS.items():
            if extension != ".pdf":
                continue
            with self.subTest(document=basename):
                pages = sorted((PACK / "page_images").glob(f"{basename}_page_*.png"))
                self.assertGreaterEqual(len(pages), 1, f"no page images for {basename}")
                for page in pages:
                    self.assertGreater(page.stat().st_size, 0)

    def test_no_orphan_pack_files(self) -> None:
        prompt_names = {p.stem for p in (PACK / "prompts").glob("*.txt")}
        answer_names = {p.stem for p in (PACK / "ground_truth").glob("*.json")}
        self.assertEqual(prompt_names, set(DOCUMENTS))
        self.assertEqual(answer_names, set(DOCUMENTS))

    def test_followup_files_exist_and_match_documents(self) -> None:
        followups_md = PACK / "FOLLOWUP_PROMPTS.md"
        followups_json = PACK / "Followup_Prompts_and_Answers.json"
        for path in (followups_md, followups_json, PACK / "START_HERE.md"):
            self.assertTrue(path.is_file(), f"missing {path}")
        qa = json.loads(followups_json.read_text(encoding="utf-8"))
        self.assertEqual(set(qa), set(DOCUMENTS))
        text = followups_md.read_text(encoding="utf-8")
        headings = set(re.findall(r"^## (\d{2}_.+)$", text, flags=re.MULTILINE))
        self.assertEqual(headings, set(DOCUMENTS))


class ReferenceFixtureTests(unittest.TestCase):
    def test_reference_answer_keys_present_and_parse(self) -> None:
        expected = [
            "expected_invoice_clean.json",
            "expected_invoice_blank_po.json",
            "expected_invoice_bad_total.json",
            "expected_invoice_blurred_number.json",
            "expected_invoice_phone_photo.json",
        ]
        for name in expected:
            with self.subTest(reference=name):
                path = REFERENCE / name
                self.assertTrue(path.is_file(), f"missing {path}")
                json.loads(path.read_text(encoding="utf-8"))
        chart = REFERENCE / "visitor_chart.csv"
        self.assertTrue(chart.is_file())
        self.assertIn("month", chart.read_text(encoding="utf-8").splitlines()[0].lower())


if __name__ == "__main__":
    unittest.main()
