"""Unit tests for the shared parser, schema and deterministic review checks.

Run from the project root:
    uv run python -m unittest -v test_client.py
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal
from pathlib import Path

import validate_response
from patram_client import (
    Invoice,
    draft_json,
    parse_invoice,
    review_flags,
    review_status,
)

FIXTURES = Path(__file__).parent / "fixtures"
ADVANCED_GROUND_TRUTH = (
    Path(__file__).parent / "Patram_Advanced_Challenge_Pack" / "ground_truth"
)


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def as_json(data: object) -> str:
    return json.dumps(data)


class SchemaTests(unittest.TestCase):
    def test_schema_clean_parses_with_decimal_money(self) -> None:
        invoice = parse_invoice(as_json(load_fixture("invoice_clean.json")))
        self.assertIsInstance(invoice, Invoice)
        self.assertEqual(invoice.invoice_number, "INV-DEMO-102")
        self.assertEqual(invoice.currency, "INR")
        self.assertEqual(invoice.payment_status, "PAID")
        self.assertEqual(len(invoice.line_items), 2)
        for money in (invoice.subtotal, invoice.tax, invoice.grand_total):
            self.assertIsInstance(money, Decimal)
        self.assertEqual(invoice.subtotal, Decimal("2500"))

    def test_required_key_absent_is_schema_error(self) -> None:
        data = load_fixture("invoice_clean.json")
        del data["invoice_number"]
        with self.assertRaises(ValueError):
            parse_invoice(as_json(data))

    def test_extra_key_is_schema_error(self) -> None:
        data = load_fixture("invoice_clean.json")
        with self.subTest(location="root"):
            data["surprise"] = 1
            with self.assertRaises(ValueError):
                parse_invoice(as_json(data))
        data = load_fixture("invoice_clean.json")
        with self.subTest(location="line_item"):
            data["line_items"][0]["surprise"] = 1
            with self.assertRaises(ValueError):
                parse_invoice(as_json(data))

    def test_null_is_schema_valid_and_flagged(self) -> None:
        data = load_fixture("invoice_clean.json")
        data["purchase_order_number"] = None
        data["missing_or_unreadable"] = []
        invoice = parse_invoice(as_json(data))
        self.assertIsNone(invoice.purchase_order_number)
        self.assertIn("Missing purchase order number.", review_flags(invoice))

    def test_blank_string_is_flagged_like_missing(self) -> None:
        data = load_fixture("invoice_clean.json")
        data["seller"] = "   "
        invoice = parse_invoice(as_json(data))
        self.assertIn("Missing seller.", review_flags(invoice))


class ParserTests(unittest.TestCase):
    def test_malformed_json_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice('{"invoice_number": "X", ')

    def test_top_level_array_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(as_json([1, 2, 3]))

    def test_markdown_fenced_json_rejected(self) -> None:
        fenced = "```json\n" + as_json(load_fixture("invoice_clean.json")) + "\n```"
        with self.assertRaises(ValueError):
            parse_invoice(fenced)

    def test_duplicate_key_rejected(self) -> None:
        raw = as_json(load_fixture("invoice_clean.json"))
        duped = raw.replace('"currency": "INR"', '"currency": "INR", "currency": "INR"')
        with self.assertRaises(ValueError):
            parse_invoice(duped)

    def test_nonfinite_number_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice('{"grand_total": Infinity}')
        with self.assertRaises(ValueError):
            parse_invoice('{"grand_total": NaN}')


class InvalidValueTests(unittest.TestCase):
    def _mutated(self, mutate) -> str:
        data = load_fixture("invoice_clean.json")
        mutate(data)
        return as_json(data)

    def test_negative_money_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d.update(tax=-1)))

    def test_bool_amount_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d.update(tax=True)))

    def test_overprecision_money_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d.update(tax="450.999")))

    def test_money_with_currency_sign_or_comma_rejected(self) -> None:
        for bad in ("₹450", "1,000", "INR 450"):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                parse_invoice(self._mutated(lambda d, v=bad: d.update(tax=v)))

    def test_invalid_date_rejected(self) -> None:
        for bad in ("2026-13-45", "15/12/2026", "not-a-date"):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                parse_invoice(self._mutated(lambda d, v=bad: d.update(invoice_date=v)))

    def test_invalid_currency_and_status_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d.update(currency="USD")))
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d.update(payment_status="PAIDish")))

    def test_fractional_and_bool_quantity_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d["line_items"][0].update(quantity=1.5)))
        with self.assertRaises(ValueError):
            parse_invoice(self._mutated(lambda d: d["line_items"][0].update(quantity=True)))

    def test_money_accepts_decimal_strings(self) -> None:
        data = load_fixture("invoice_clean.json")
        data["tax"] = "450.00"
        invoice = parse_invoice(as_json(data))
        self.assertEqual(invoice.tax, Decimal("450.00"))


class ReviewFlagTests(unittest.TestCase):
    def _flags(self, mutate) -> list[str]:
        data = load_fixture("invoice_clean.json")
        mutate(data)
        return review_flags(parse_invoice(as_json(data)))

    def test_line_total_mismatch_flagged(self) -> None:
        flags = self._flags(lambda d: d["line_items"][0].update(line_total=1700))
        self.assertTrue(any(f.startswith("Row 1 line total mismatch") for f in flags))

    def test_subtotal_mismatch_flagged(self) -> None:
        flags = self._flags(lambda d: d.update(subtotal=2600))
        self.assertTrue(any(f.startswith("Subtotal mismatch") for f in flags))

    def test_null_tax_flags_missing_without_false_arithmetic(self) -> None:
        flags = self._flags(lambda d: d.update(tax=None))
        self.assertIn("Missing tax.", flags)
        self.assertFalse(any(f.startswith("Grand total mismatch") for f in flags))

    def test_null_row_operand_flags_row_without_arithmetic(self) -> None:
        flags = self._flags(lambda d: d["line_items"][0].update(unit_price=None))
        self.assertIn("Row 1: missing unit price.", flags)
        self.assertFalse(any(f.startswith("Row 1 line total mismatch") for f in flags))
        # Row 2 still checks out; subtotal check skipped because one row is incomplete.
        self.assertFalse(any(f.startswith("Subtotal mismatch") for f in flags))

    def test_empty_line_items_flagged(self) -> None:
        flags = self._flags(lambda d: d.update(line_items=[]))
        self.assertIn("No line items extracted.", flags)
        self.assertEqual(review_status(flags), "NEEDS_REVIEW")

    def test_money_precision_is_exact(self) -> None:
        data = {
            "invoice_number": "INV-P",
            "invoice_date": "2026-12-15",
            "seller": "S",
            "purchase_order_number": "PO-P",
            "currency": "INR",
            "line_items": [
                {"description": "a", "quantity": 1, "unit_price": 0.10, "line_total": 0.10},
                {"description": "b", "quantity": 1, "unit_price": 0.20, "line_total": 0.20},
            ],
            "subtotal": 0.30,
            "tax": 0,
            "grand_total": 0.30,
            "payment_status": "PAID",
            "missing_or_unreadable": [],
        }
        invoice = parse_invoice(as_json(data))
        self.assertEqual(review_flags(invoice), [])
        self.assertEqual(review_status(review_flags(invoice)), "CHECKS_PASSED")

    def test_model_reported_labels_are_used_verbatim(self) -> None:
        flags = self._flags(
            lambda d: d.update(missing_or_unreadable=["Purchase order no."])
        )
        self.assertIn("Model reported missing or unreadable: Purchase order no.", flags)

    def test_blank_labels_in_missing_list_are_ignored(self) -> None:
        flags = self._flags(lambda d: d.update(missing_or_unreadable=["", "  "]))
        self.assertEqual(flags, [])


class DraftTests(unittest.TestCase):
    def test_draft_round_trip_preserves_values(self) -> None:
        invoice = parse_invoice(as_json(load_fixture("invoice_clean.json")))
        draft = json.loads(draft_json(invoice))
        # Money is serialized as decimal strings, dates as ISO strings.
        self.assertEqual(draft["grand_total"], "2950")
        self.assertEqual(draft["invoice_date"], "2026-12-15")
        self.assertEqual(draft["line_items"][0]["quantity"], 2)
        reparsed = parse_invoice(json.dumps(draft))
        self.assertEqual(reparsed.grand_total, Decimal("2950"))
        self.assertEqual(review_flags(reparsed), [])


class CliTests(unittest.TestCase):
    def _run_cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = validate_response.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_cli_clean_fixture_passes(self) -> None:
        code, out, _ = self._run_cli(str(FIXTURES / "invoice_clean.json"))
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[0], "CHECKS_PASSED")

    def test_cli_missing_file_exits_2_without_traceback(self) -> None:
        code, out, err = self._run_cli("does_not_exist.json")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", out + err)
        self.assertIn("Could not read file", err)

    def test_cli_malformed_json_exits_2_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            code, out, _ = self._run_cli(str(bad))
        self.assertEqual(code, 2)
        self.assertEqual(out.splitlines()[0], "INVALID_JSON_OR_SCHEMA")
        self.assertNotIn("Traceback", out)

    def test_cli_schema_error_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "schema.json"
            data = load_fixture("invoice_clean.json")
            del data["seller"]
            bad.write_text(as_json(data), encoding="utf-8")
            code, out, _ = self._run_cli(str(bad))
        self.assertEqual(code, 2)
        self.assertEqual(out.splitlines()[0], "INVALID_JSON_OR_SCHEMA")


class AdvancedSchemaBoundaryTests(unittest.TestCase):
    """Advanced pack ground truths must NOT validate as simple invoices."""

    def test_advanced_ground_truth_rejected_by_simple_parser(self) -> None:
        for name in ("01_dense_gst_invoice.json", "09_electricity_utility_bill.json"):
            with self.subTest(advanced_document=name):
                raw = (ADVANCED_GROUND_TRUTH / name).read_text(encoding="utf-8")
                with self.assertRaises(ValueError):
                    parse_invoice(raw)

    def test_advanced_json_produces_no_draft(self) -> None:
        raw = (ADVANCED_GROUND_TRUTH / "01_dense_gst_invoice.json").read_text(
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            parse_invoice(raw)
        # Never mislabel an advanced document as a validated simple invoice.


if __name__ == "__main__":
    unittest.main()
