"""Streamlit smoke and interaction tests using Streamlit's AppTest harness.

Covers the seven interaction scenarios from the spec's verification plan
without needing a browser. Run from the project root:
    uv run python -m unittest -v test_app.py
"""

from __future__ import annotations

import io
import json
import unittest
from pathlib import Path

import pymupdf
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures"


def load_fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def make_pdf(pages: int) -> bytes:
    doc = pymupdf.open()
    for _ in range(pages):
        page = doc.new_page()
        page.insert_text((72, 72), "Fictional invoice page")
    data = doc.tobytes()
    doc.close()
    return data


class AppInteractionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
        self.at.run()
        self.assertFalse(self.at.exception)

    def _paste_and_validate(self, text: str) -> None:
        self.at.text_area(key="json_text").set_value(text)
        self.at.button(key="validate_button").click()
        self.at.run()
        self.assertFalse(self.at.exception)

    def test_clean_json_passes_with_downloadable_draft(self) -> None:
        self._paste_and_validate(load_fixture("invoice_clean.json"))
        self.assertEqual([s.value for s in self.at.success], ["CHECKS_PASSED"])
        self.assertFalse(self.at.warning)
        self.assertFalse(self.at.error)
        # Both line items are in the rendered draft.
        draft = self.at.session_state["result"]["draft"]
        parsed = json.loads(draft)
        self.assertEqual(len(parsed["line_items"]), 2)
        # The download button serves this exact draft; money stays a string.
        self.assertEqual(self.at.download_button[0].label, "Download draft JSON")
        self.assertEqual(parsed["grand_total"], "2950")
        self.assertIsInstance(parsed["grand_total"], str)

    def test_blank_po_needs_review_but_download_stays_enabled(self) -> None:
        self._paste_and_validate(load_fixture("invoice_blank_po.json"))
        self.assertEqual([w.value for w in self.at.warning], ["NEEDS_REVIEW"])
        self.assertFalse(self.at.success)
        draft = json.loads(self.at.session_state["result"]["draft"])
        self.assertIsNone(draft["purchase_order_number"])
        self.assertEqual(len(self.at.download_button), 1)

    def test_bad_total_shows_difference_and_preserves_printed_value(self) -> None:
        self._paste_and_validate(load_fixture("invoice_bad_total.json"))
        self.assertEqual([w.value for w in self.at.warning], ["NEEDS_REVIEW"])
        flags = "\n".join(m.value for m in self.at.markdown)
        self.assertIn("difference INR 40.00", flags)
        draft = json.loads(self.at.session_state["result"]["draft"])
        self.assertEqual(draft["grand_total"], "2990")

    def test_malformed_json_is_invalid_with_no_download_and_no_crash(self) -> None:
        self._paste_and_validate("{not valid json")
        self.assertEqual([e.value for e in self.at.error], ["INVALID_JSON_OR_SCHEMA"])
        self.assertEqual(len(self.at.download_button), 0)
        self.assertFalse(self.at.success)

    def test_empty_input_is_invalid_without_crash(self) -> None:
        self._paste_and_validate("   ")
        self.assertEqual([e.value for e in self.at.error], ["INVALID_JSON_OR_SCHEMA"])
        self.assertEqual(len(self.at.download_button), 0)

    def test_editing_text_clears_stale_result_until_revalidation(self) -> None:
        self._paste_and_validate(load_fixture("invoice_clean.json"))
        self.assertTrue(self.at.success)
        # User edits the JSON: previous status/draft must not linger.
        self.at.text_area(key="json_text").set_value('{"invoice_number": "X"}')
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertFalse(self.at.success)
        self.assertFalse(self.at.warning)
        self.assertFalse(self.at.error)
        self.assertEqual(len(self.at.download_button), 0)

    def test_jpg_upload_previews(self) -> None:
        jpg_bytes = (ROOT / "assets" / "invoice_phone_photo.jpg").read_bytes()
        self.at.file_uploader(key="source_upload").upload(
            "invoice_phone_photo.jpg", jpg_bytes, "image/jpeg"
        )
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertGreaterEqual(len(self.at.image), 1)
        self.assertFalse(self.at.warning)

    def test_single_page_pdf_previews_and_multipage_is_rejected(self) -> None:
        self.at.file_uploader(key="source_upload").upload(
            "one.pdf", make_pdf(1), "application/pdf"
        )
        self.at.run()
        self.assertGreaterEqual(len(self.at.image), 1)
        self.assertFalse(self.at.warning)

        fresh = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
        fresh.run()
        fresh.file_uploader(key="source_upload").upload(
            "two.pdf", make_pdf(2), "application/pdf"
        )
        fresh.run()
        self.assertTrue(any("single-page" in w.value for w in fresh.warning))
        self.assertEqual(len(fresh.image), 0)

    def test_corrupt_pdf_does_not_crash(self) -> None:
        self.at.file_uploader(key="source_upload").upload(
            "corrupt.pdf", b"%PDF-not-really", "application/pdf"
        )
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertTrue(self.at.warning)

    def test_fixture_selectbox_loads_offline_sample_with_provenance(self) -> None:
        self.at.selectbox(key="fixture_choice").set_value("invoice_clean.json")
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertIn("INV-DEMO-102", self.at.session_state["json_text"])
        self.assertIn("Synthetic offline fixture", self.at.session_state["json_provenance"])
        self.at.button(key="validate_button").click()
        self.at.run()
        self.assertEqual([s.value for s in self.at.success], ["CHECKS_PASSED"])
        provenance = "\n".join(c.value for c in self.at.caption)
        self.assertIn("invoice_clean.json", provenance)
        self.assertIn("not a live model extraction", provenance)

    def test_changing_source_upload_clears_stale_result(self) -> None:
        self._paste_and_validate(load_fixture("invoice_clean.json"))
        self.assertTrue(self.at.success)
        # Swap the source invoice without touching the JSON: the previous
        # status/draft must clear even though the JSON text is unchanged.
        self.at.file_uploader(key="source_upload").upload(
            "invoice_blank_po.png",
            (ROOT / "assets" / "invoice_blank_po.png").read_bytes(),
            "image/png",
        )
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertFalse(self.at.success)
        self.assertFalse(self.at.warning)
        self.assertEqual(len(self.at.download_button), 0)

    def test_fresh_app_is_paste_mode_without_credentials(self) -> None:
        caption = self.at.caption[0].value
        self.assertIn("Manual Playground JSON — No API Key Required", caption)

    def test_mode_selectbox_offers_paste_playground_json(self) -> None:
        mode = self.at.selectbox(key="mode")
        self.assertEqual(mode.value, "Paste Playground JSON")
        self.assertEqual(mode.options, ["Paste Playground JSON"])
        mode.set_value("Paste Playground JSON")
        self.at.run()
        self.assertFalse(self.at.exception)


if __name__ == "__main__":
    unittest.main()
