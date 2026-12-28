"""Regression tests on the bundled synthetic fixture files.

PROVENANCE: the JSON files in ``fixtures/`` are SYNTHETIC answer-key fixtures
hand-built from the fictional invoice images and the expected source data in
``reference/``. They are NOT actual Patram Playground model outputs — no live
responses were available when this project was created, and these tests never
make network requests or call a model.

The filename ``test_live_responses.py`` is kept for command compatibility with
the tutorial script (Section 7). Genuine Playground captures belong in
``responses/`` (see ``responses/README.md``); when they exist, validate them
separately and report the ACTUAL observed results — they need not match the
fixtures, and a failing live response must never be presented as valid.
"""

from __future__ import annotations

import json
import unittest
from decimal import Decimal
from pathlib import Path

from patram_client import draft_json, parse_invoice, review_flags, review_status

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class ResponseRegressionTests(unittest.TestCase):
    def test_clean_fixture_passes_all_checks(self) -> None:
        invoice = parse_invoice(json.dumps(load("invoice_clean.json")))
        flags = review_flags(invoice)
        self.assertEqual(flags, [])
        self.assertEqual(review_status(flags), "CHECKS_PASSED")

    def test_blank_po_fixture_needs_review(self) -> None:
        data = load("invoice_blank_po.json")
        self.assertIsNone(data["purchase_order_number"])
        self.assertEqual(data["missing_or_unreadable"], ["Purchase order no."])
        invoice = parse_invoice(json.dumps(data))
        flags = review_flags(invoice)
        self.assertEqual(review_status(flags), "NEEDS_REVIEW")
        # The independent missing-value check and the model-reported label
        # are two separate flags.
        self.assertIn("Missing purchase order number.", flags)
        self.assertIn("Model reported missing or unreadable: Purchase order no.", flags)
        self.assertEqual(len(flags), 2)

    def test_blank_po_canonical_label_fixture_variant(self) -> None:
        data = load("invoice_blank_po_canonical.json")
        self.assertEqual(data["missing_or_unreadable"], ["purchase_order_number"])
        flags = review_flags(parse_invoice(json.dumps(data)))
        self.assertIn(
            "Model reported missing or unreadable: purchase_order_number.", flags
        )
        self.assertIn("Missing purchase order number.", flags)

    def test_bad_total_fixture_flags_difference_40(self) -> None:
        invoice = parse_invoice(json.dumps(load("invoice_bad_total.json")))
        flags = review_flags(invoice)
        self.assertEqual(review_status(flags), "NEEDS_REVIEW")
        self.assertEqual(
            flags,
            ["Grand total mismatch: expected INR 2950.00, "
             "printed INR 2990.00, difference INR 40.00."],
        )
        # The extracted (printed) value is preserved in the draft, not corrected.
        draft = json.loads(draft_json(invoice))
        self.assertEqual(draft["grand_total"], "2990")
        self.assertEqual(invoice.grand_total, Decimal("2990"))


if __name__ == "__main__":
    unittest.main()
