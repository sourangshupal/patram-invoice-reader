"""CLI: validate a Patram Playground invoice JSON response.

Usage:
    python validate_response.py responses/invoice_clean.json

Exit codes: 0 for parsed invoices (checks passed or need review),
2 for a missing/unreadable file, malformed JSON or schema error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from patram_client import draft_json, parse_invoice, review_flags, review_status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a Patram Playground invoice JSON response."
    )
    parser.add_argument("path", help="Path to a JSON response file (UTF-8).")
    parser.add_argument(
        "--draft",
        action="store_true",
        help="Also print the serialized draft JSON after the status and flags.",
    )
    args = parser.parse_args(argv)

    try:
        raw = Path(args.path).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Could not read file {args.path!r}: {exc}", file=sys.stderr)
        return 2

    try:
        invoice = parse_invoice(raw)
    except ValueError as exc:
        print("INVALID_JSON_OR_SCHEMA")
        print(f"Could not parse the response: {exc}")
        return 2

    flags = review_flags(invoice)
    print(review_status(flags))
    if flags:
        for flag in flags:
            print(f"- {flag}")
    else:
        print("No review flags.")

    if args.draft:
        print()
        print(draft_json(invoice))
    return 0


if __name__ == "__main__":
    sys.exit(main())
