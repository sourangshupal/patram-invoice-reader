# Patram 1.5 Advanced Invoice Reader — Updated Implementation Specification

**Audience:** coding agent implementing and verifying the tutorial companion project  
**Scope:** advanced revised recording script (26-minute edition, 28 December 2026). Sections 1–6: recording assets and Playground demonstrations; Sections 7–8: required minimal local implementation; Section 9: conceptual self-hosting only. This supersedes the earlier implementation specification.  
**Goal:** a small, understandable, reproducible demo that runs locally on CPU and takes approximately five minutes to explain. Treat this document as the implementation brief, not as a claim that a working application already exists.

## 1. Instructions to the coding agent

If an existing invoice-reader project is provided, inspect its files and update it in place, preserving useful working code and user changes. Otherwise implement the complete project in a new directory named `patram-invoice-reader`. Do not overwrite user-owned responses or personal files. Treat the revised script as the recording reference and this specification as the implementation contract. Build the files, generate a real UV lockfile, run the tests, start the app, and verify the user interactions. Do not merely provide code snippets or a plan. Prefer clear functions and short modules over frameworks or abstractions. Do not modify the source recording script or its supplied assets. Do not add authentication, a database, a queue, an OCR engine, LLM orchestration, Docker, cloud deployment, or a custom frontend.

**Core workflow:** Patram Playground (manual extraction) → raw JSON file or pasted JSON → Pydantic schema → deterministic Python arithmetic/review checks → Streamlit review + draft JSON download.

The main application must run without a GPU, credentials, internet access at runtime, or a live Patram API once dependencies are installed. It does not perform OCR or model inference in paste mode. **No hosted API key exists for this demonstration.** Do not add a hosted endpoint, embed the Playground, automate the website, fabricate a live response, or require a GPU. The app is shown only in Section 8, not the introduction or Section 9.

## 2. Inputs, scope and provenance

The ZIP is the complete handoff. Read its root `START_HERE.md`, this specification and `recording_context/Patram_1.5_Advanced_Revised_Recording_Script.docx` before coding. The corresponding [Google Docs script](https://docs.google.com/document/d/1zl0ALG1Ggfbps7g1LBw1IzslUuACysyupnLVBDJx3bw/edit?usp=drivesdk) is for reference; do not edit it. The included DOCX is the exact advanced recording edition supplied at handoff.

### Core app inputs (simple invoice schema)

- `assets/` contains the six original fictional input images. Preserve all filenames.
- `reference/` contains five source-authored invoice JSON answer keys and the chart CSV; `Rehearsal_Guide.txt` records the original prompts.
- `fixtures/` contains three ready-to-use synthetic JSON regression cases called `invoice_clean.json`, `invoice_blank_po.json` and `invoice_bad_total.json`, plus `invoice_blank_po_canonical.json` for testing the alternate missing-field label. They are not live Patram outputs.
- `responses/` initially contains only a README. Store actual captured raw Playground responses there, using the three filenames from Section 7, without transforming them or overwriting genuine user files. A syntactically invalid live output must be preserved and reported as invalid.
- If genuine outputs do not exist, run the three fixture files directly and say clearly that the validation demo uses synthetic sample data. The supplied fixture JSONs must never be represented as model outputs. Do not fabricate a live extraction or claim live validation tests passed. Preserve the reported missing-PO label `Purchase order no.` as a synthetic regression variant; the canonical key `purchase_order_number` must work too.
- The standalone chart, phone-photo simulation and blurred invoice are optional Playground cases. No standalone chart reader is required.

### Advanced Playground assets (different schemas, not local validator inputs)

The included folder `Patram_Advanced_Challenge_Pack/` preserves the original pack structure: `documents/`, `prompts/`, `ground_truth/`, `page_images/`, the follow-up prompts/answers, and its original guide. Copy this directory intact into the project as `advanced_documents/` or preserve its original name; document the path mapping in README. The script uses paths relative to the advanced pack. Each of the 11 primary inputs has a same-basename prompt TXT and source-data answer JSON. The 5 PDFs have 11 ordered page-image fallbacks. See table below for the recording sequence.

| Script section | Advanced input (relative to documents/) | Principal check |
|---|---|---|
| 1–2, 6 | `09_electricity_utility_bill.pdf` | Two pages, 12 months of billing history, 30 daily readings; due INR 50,974.98, early INR 50,794.98, late INR 51,234.98; May 2026 4,050 kWh; peak 1,050 kWh; consumer GSTIN absent |
| 1, 5 | `01_dense_gst_invoice.png` | 16 lines, GST 5/12/18%, taxable subtotal 44,421, tax 7,179.06, grand total 51,600.06; PAID, payment method absent |
| 4 | `06_mixed_document_bundle.pdf` | Page 1 purchase order, page 2 tax invoice, page 3 delivery note |
| 5 | `08_obscured_invoice_missing_po.png` | Invoice number masked, PO absent; both null |
| 5 | `07_discount_roundoff_mismatch.png` | Printed 63,017.50; computed 62,942.50; difference 75.00 |
| 6 | `05_degraded_scan_invoice.png` | Source invoice BL-26-8792, 45,539.58; justified abstention acceptable |
| 6 | `03_hindi_english_invoice.png` | 12 bilingual descriptions in order |
| Optional | `02_multipage_corporate_invoice.pdf` | 26 rows, final total 86,769.96 |
| Optional | `04_handwritten_style_invoice.png` | PAID, method unspecified; simulated handwriting |
| Optional | `10_hospital_itemized_statement.pdf` | 28 charges, patient balance 12,120 |
| Optional | `11_telecom_usage_bill.pdf` | Current charges 5,116.48, final due 5,496.48 |

**Do not send advanced JSON to the simple invoice schema or alter the schema merely to accommodate these files.** The advanced cases use different tax semantics, discounts, freight, rounding, tax-inclusive line totals, and document-specific structures. For example the advanced 01 totals cannot be validated by summing the tax-inclusive line totals and then adding tax again. Case 07's INR 75 mismatch is a Playground demonstration separate from the original INR 40 Python regression. Dedicated parsers/validators are explicitly out of scope unless requested later.

Use the exact recording prompts printed in the DOCX; for full-schema extraction use the matching TXT file from the advanced pack. Ground truth describes source values, not verified model output. Upload documents, never ground-truth JSON or answer files. If the Playground cannot accept PDF/multiple pages, use page images in original order; don't claim a multi-page run when only single pages were sent.

### Recording context

Copy the latest DOCX into `docs/` and all eight Mermaid workflows into `workflows/` without changing them. They explain the conceptual pipeline and do not imply that model serving or multimodal RAG is being implemented. Only the supplied fictional documents should be used for demonstrations.

## 3. Project structure

The coding agent must create the runtime project, not just copy this handoff ZIP.

```text
patram-invoice-reader/
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock                         # generated by uv, never hand-written
├── README.md
├── patram_client.py                # prompt, Pydantic models, parser, review flags
├── validate_response.py            # one-file CLI using the shared functions
├── app.py                          # Streamlit source preview and local review
├── test_client.py                  # unittest unit tests
├── test_live_responses.py          # offline regression tests; historical name
├── assets/                         # original six images, unchanged
├── reference/                      # original source answer keys and chart CSV
├── fixtures/                       # synthetic regression JSONs (4 files)
│   ├── invoice_clean.json
│   ├── invoice_blank_po.json
│   ├── invoice_blank_po_canonical.json
│   └── invoice_bad_total.json
├── responses/                      # genuine captured JSON only, optional
│   └── README.md
├── advanced_documents/             # full advanced pack, unchanged
│   ├── documents/
│   ├── prompts/
│   ├── ground_truth/
│   ├── page_images/
│   ├── START_HERE.md
│   ├── FOLLOWUP_PROMPTS.md
│   └── Followup_Prompts_and_Answers.json
├── workflows/                      # all 8 Mermaid files
└── docs/                           # new specification and latest DOCX
```

Keep the original filename `test_live_responses.py` so the recorded command runs, but always run synthetic fixture regressions offline. If genuine responses exist, test them separately and report actual observed results; they need not match ground truth. Do not assert a failing live response is valid. Keep actual raw responses isolated; never replace or co-mingle provenance.

## 4. Python environment (UV)

Use Python 3.13 and Pydantic v2. Use the standard library for `unittest`, JSON, Decimal and CLI argument parsing. Use Streamlit for the UI, Pillow for image decoding, and PyMuPDF for a one-page PDF preview. Do not add pandas, LangChain or an OpenAI SDK as application dependencies.

Suggested `pyproject.toml`:

```toml
[project]
name = "patram-invoice-reader"
version = "0.1.0"
description = "Demo invoice review with Patram Playground JSON"
requires-python = ">=3.13,<3.14"
dependencies = [
    "pydantic>=2,<3",
    "streamlit>=1,<2",
    "pillow",
    "pymupdf",
]

[tool.uv]
package = false
```

Use `3.13` as the contents of `.python-version`. Ignore `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `.streamlit/secrets.toml`, and OS/editor cache files. Commit or deliver `uv.lock` alongside `pyproject.toml`. The agent must resolve dependencies on the actual implementation environment; do not invent locked versions.

```bash
cd patram-invoice-reader
uv python install 3.13
uv python pin 3.13
uv sync
uv lock --check
uv run python --version
uv run python -m unittest -v test_client.py test_live_responses.py
```

If UV or Python is already installed, reuse it. The README should list prerequisites and explain that the first sync needs package access. When reproducing the finished project, `uv sync --locked` must succeed. If the environment cannot download dependencies, report the blocker instead of claiming a passing build.

## 5. Exact extraction prompt

Define one `PROMPT` constant in `patram_client.py` and include it in README for manual use. The app can show it in a collapsed expander.

```text
Read this fictional invoice. Return exactly one JSON object, without Markdown, with keys invoice_number, invoice_date, seller, purchase_order_number, currency, line_items (each with description, quantity, unit_price, line_total), subtotal, tax, grand_total, payment_status, and missing_or_unreadable (list of field names). Extract every row, use YYYY-MM-DD for the date, numeric amounts in INR, and PAID or UNPAID only if explicitly shown. Copy printed amounts exactly; do not recalculate or guess. Use null for missing or unreadable values.
```

The user submits this manually to the Patram Playground in a fresh chat for every invoice and copies the JSON response. Do not automate the Playground, scrape responses, or treat its credits as hosted API access.

## 6. Data contract and parser — `patram_client.py`

Define two Pydantic v2 models `LineItem` and `Invoice`, both with `ConfigDict(extra="forbid")`. Every named key is required, even nullable keys (do not use `= None` defaults). Use descriptive type hints.

| Model | Field | Type and rules |
|---|---|---|
| LineItem | description | str or null |
| LineItem | quantity | positive integer or null (reject booleans and fractional counts for this demo) |
| LineItem | unit_price, line_total | nonnegative finite Decimal or null |
| Invoice | invoice_number, seller, purchase_order_number | str or null |
| Invoice | invoice_date | ISO YYYY-MM-DD date or null; reject impossible dates |
| Invoice | currency | literal INR or null |
| Invoice | line_items | list of LineItem; empty list allowed but flagged |
| Invoice | subtotal, tax, grand_total | nonnegative finite Decimal or null |
| Invoice | payment_status | literal PAID, UNPAID, or null |
| Invoice | missing_or_unreadable | list of strings, no arbitrary nested objects |

Recommended money alias: `Annotated[Decimal, Field(ge=0, allow_inf_nan=False, decimal_places=2)]` (use nullable union where specified). Use exact Decimal arithmetic; do not cast money to float. Accept JSON numeric amounts and decimal strings so exported drafts can be parsed again. Reject booleans, nonfinite numbers, invalid text, currency signs/commas, negative values and overprecision; do not silently round. Validate the raw ISO date string before converting to a date. Blank text, if allowed by the schema, is flagged like missing data.

Implement these shared functions:

- `parse_invoice(raw: str) -> Invoice`: use `json.loads(raw, parse_float=Decimal)` with a duplicate-key guard and a rejected nonfinite constant handler, then `Invoice.model_validate(...)` (without modifying the source values). Require one top-level object; invalid JSON, Markdown wrappers, extra/missing keys and invalid field types produce a clear validation error. Do not silently strip a Markdown code fence or fill absent keys. User can copy the raw JSON using Source view.
- `review_flags(invoice: Invoice) -> list[str]`: deterministic checks in section 7, plain English messages and stable order.
- `review_status(flags: list[str]) -> str`: `CHECKS_PASSED` if no flags; otherwise `NEEDS_REVIEW`.
- `draft_json(invoice: Invoice) -> str`: use `invoice.model_dump_json(indent=2)`; dates are ISO strings, money fields decimal strings, nulls preserved and quantities integers. This exports the **extracted** values, not corrected financial figures. Display the status/flags separately.

Use a single implementation of parsing and review logic called from the CLI and Streamlit. Do not deduce missing extracted values from neighbouring fields, substitute zeros for nulls, or normalize the raw response in place.

## 7. Deterministic Python checks

For valid structured input, produce a review flag for each issue:

1. Required business values absent/blank: invoice number, invoice date, seller, PO number, currency, payment status, subtotal, tax, grand total. If no line items, flag that. Report incomplete description, quantity, unit price or line total per row.
2. If all three row amounts are present, compare `Decimal(quantity) * unit_price` with the stated `line_total`. Flag mismatch with row number, expected, printed and difference.
3. If at least one row exists and every line total and subtotal are present, compare sum of line totals with printed subtotal. Flag mismatch.
4. If subtotal, tax and grand total are present, compare `subtotal + tax` with printed grand total. Flag mismatch. Use absolute difference in rupees for display; keep arithmetic exact. If operands are missing, flag the relevant missing values and do not report a false arithmetic pass or fabricate numbers.
5. For each non-empty string in `missing_or_unreadable`, generate a model-reported missing/unreadable review flag using the supplied label. This deliberately accepts printed labels, e.g. `Purchase order no.`. Even if a model list is empty, missing critical values must be flagged independently.

Simple reference logic (implement all checks, not just this excerpt):

```python
def review_status(flags: list[str]) -> str:
    return "NEEDS_REVIEW" if flags else "CHECKS_PASSED"

# Inside review_flags(invoice), after checking for missing operands:
if all(x is not None for x in (invoice.subtotal, invoice.tax, invoice.grand_total)):
    expected = invoice.subtotal + invoice.tax
    if expected != invoice.grand_total:
        difference = abs(invoice.grand_total - expected)
        flags.append(
            f"Grand total mismatch: expected INR {expected:.2f}, "
            f"printed INR {invoice.grand_total:.2f}, "
            f"difference INR {difference:.2f}."
        )
```

Schema errors have a separate status `INVALID_JSON_OR_SCHEMA`; no business-check status or draft download should be shown for unparseable input. A missing but explicitly null field is schema-valid and can trigger business review. Passing checks is not accounting approval or proof that every field was extracted correctly.

## 8. Three core fixtures (source-data answer keys)

Use these exact values for offline regression tests. The bundled file `fixtures/invoice_clean.json`:

```json
{
  "invoice_number": "INV-DEMO-102",
  "invoice_date": "2026-12-15",
  "seller": "Demo Supplies Studio",
  "purchase_order_number": "PO-DEMO-019",
  "currency": "INR",
  "line_items": [
    {"description": "Notebook set", "quantity": 2, "unit_price": 800, "line_total": 1600},
    {"description": "Desk organizer", "quantity": 1, "unit_price": 900, "line_total": 900}
  ],
  "subtotal": 2500,
  "tax": 450,
  "grand_total": 2950,
  "payment_status": "PAID",
  "missing_or_unreadable": []
}
```

The other supplied core fixture files are independent copies with these modifications only:

| File | Changes | Expected status |
|---|---|---|
| invoice_clean.json | None | CHECKS_PASSED, flags empty |
| invoice_blank_po.json | purchase_order_number = null; missing_or_unreadable = ["Purchase order no."] for the reported-label regression | NEEDS_REVIEW; missing PO and model-reported missing PO |
| invoice_bad_total.json | grand_total = 2990 | NEEDS_REVIEW; expected 2950, printed 2990, difference 40 |

The canonical `["purchase_order_number"]` variant is supplied as `fixtures/invoice_blank_po_canonical.json`. Test both labels. These are intentionally fictional values, not Patram output logs. The PAID stamp does not specify cash, UPI or card; do not add a payment method field.

## 9. CLI — `validate_response.py`

Use `argparse` with one positional file path. Read UTF-8 JSON, invoke shared functions, print readable status and flags (and optionally the serialized draft underneath). No interactive prompts or network calls. For readability, print the first line as the status word. Exit codes: 0 for parsed invoices whether checks pass or need review (both are expected demo cases), 2 for missing/unreadable file, malformed JSON or schema error. No traceback for anticipated user errors.

Offline commands (always available; openly label them synthetic):

```bash
uv run python validate_response.py fixtures/invoice_clean.json
uv run python validate_response.py fixtures/invoice_blank_po.json
uv run python validate_response.py fixtures/invoice_bad_total.json
```

Recording-script commands (only when genuine matching outputs have been saved to these paths):

```bash
uv run python validate_response.py responses/invoice_clean.json
uv run python validate_response.py responses/invoice_blank_po.json
uv run python validate_response.py responses/invoice_bad_total.json
```

If the genuine responses are unavailable, use the offline commands on screen. The script's response paths refer to captured responses; the fixture directory makes the provenance visible. Do not fake a successful model output.

Expected screen output (minor wording differences acceptable):

```text
CHECKS_PASSED
No review flags.

NEEDS_REVIEW
- Missing purchase order number.
- Model reported missing or unreadable: Purchase order no.

NEEDS_REVIEW
- Grand total mismatch: expected INR 2950.00, printed INR 2990.00, difference INR 40.00.
```

## 10. Streamlit application — `app.py`

**Title:** Patram 1.5 — Invoice Reader  
Use a wide, clean layout with default Streamlit widgets and no custom styling. One screen, two columns. Aim for recording-friendly text size and minimal clicks.

- Mode visible at top: **Paste Playground JSON** (default and mandatory). Show a clear label: **Manual Playground JSON — No API Key Required**. Explain that the app validates manually pasted JSON and does not call Patram. Do not display an API mode, endpoint field or extraction button.
- Left column: **Source invoice**. Upload PNG, JPG/JPEG or a single-page PDF. Preview image with Pillow; for PDF use PyMuPDF to render exactly one page and show it via `st.image`. Reject multi-page, corrupt or unsupported files with a friendly warning. No OCR or PDF text extraction. Upload is optional in paste mode so JSON alone can be checked. Multi-page advanced PDFs belong to the Playground demos, not this minimal app. Avoid storing uploaded bytes on disk.
- Right column: **Extracted JSON**. A text area accepts the raw object; optionally accept a JSON-file upload or a small selectbox for the three bundled demo fixtures. A sample selector is recommended for recording convenience; load only the named fixture and its matching source image or explicitly prompt for the matching upload. Clearly label fixture loading as synthetic/offline sample, never as model-generated live extraction. Display the selected provenance (manual pasted/unverified or synthetic fixture). Make pasted JSON editable. Provide a prominent **Validate invoice** button.
- On click, show status: green `CHECKS_PASSED`, orange `NEEDS_REVIEW`, red `INVALID_JSON_OR_SCHEMA`. Show each review flag and the parsed draft JSON through `st.json` or a JSON code block. Preserve the raw text in its own input. Display disclaimer: "Checks are structural and arithmetic; compare with the source document before using the draft."
- Show `st.download_button("Download draft JSON", ...)` for either successful parse status, including cases needing review. Return only the parsed invoice fields, filename `invoice_draft.json`, MIME `application/json`. Decimal strings must preserve precision. No download for invalid input.
- Use session state only where needed. Clear stale status/draft when the source JSON, selected fixture, source image or upload changes; never show previous results for a new invoice. Validate explicitly; no model calls during reruns.
- Handle empty JSON, malformed objects and file decoding errors without crashing. Keep source preview optional and use the matching invoice and raw response during recording.

Launch:

```bash
uv run streamlit run app.py
```

Open the URL printed in the terminal, usually http://localhost:8501.

## 11. Verification and test plan

Create a minimum of ten reproducible `unittest` tests; the examples below intentionally specify additional edge cases. These are **new tests**, not a claim of reproducing the original ten tests from the script. Run tests offline by default. Use temporary files for CLI failure scenarios and no external API.

| Test | Input/action | Expected |
|---|---|---|
| Schema clean | Load valid fixture | All keys and values parsed; money is Decimal |
| Required key absent | Delete invoice_number | Schema error |
| Extra key | Add extra key at root and in line item (subtests) | Schema error |
| Null is valid | Set PO to null, leave model list empty | Schema valid, missing PO flagged |
| Malformed / wrong JSON | Invalid JSON, array, fenced JSON, duplicate key | Parser error |
| Invalid values | Negative money, bool amount, nonfinite, >2 decimals, invalid date, invalid currency/status, fractional qty | Schema/parser error |
| Line-total mismatch | Change first line total only | Row arithmetic flag |
| Subtotal mismatch | Change subtotal only | Subtotal arithmetic flag |
| Null amounts | Null tax or a row operand | Missing field flagged, no arithmetic on null |
| Empty rows | Set line_items to [] | Missing items flagged |
| Money precision | 0.10 + 0.20 == 0.30 | No float-related mismatch |
| Draft round-trip | Export clean fixture and parse draft again | Money strings; values unchanged |
| Clean regression | fixtures/invoice_clean.json | CHECKS_PASSED, no flags |
| Blank PO regression | fixtures/invoice_blank_po.json and fixtures/invoice_blank_po_canonical.json | NEEDS_REVIEW, independent PO + model flags |
| Incorrect total regression | fixtures/invoice_bad_total.json | NEEDS_REVIEW; 2990 preserved; difference 40 |
| CLI error | Missing file / malformed JSON | Exit code 2, friendly message |
| Advanced schema boundary | Load an advanced electricity or GST ground-truth file in the simple parser | Schema error, no draft; never mislabel as a validated simple invoice |

Tests may use subtests to keep code small; count actual tests honestly.

### Streamlit smoke and interaction tests

Do not consider a passing unit suite sufficient. Start Streamlit locally and check its health endpoint or browser load; then use a browser/manual interaction or an appropriate Streamlit test harness to verify the following. A server health response alone does not prove UI interaction works.

1. Upload clean PNG and paste matching JSON → green checks passed, preview visible, both lines in output. Download and parse the JSON; confirm 2950 is a string, not a floating point amount.
2. Replace image and JSON with blank PO invoice → orange needs review and null PO. Download remains enabled.
3. Replace with bad total → orange needs review, difference INR 40, exported grand total remains 2990.
4. Paste deliberately malformed JSON → red invalid status; no stale download, no crash.
5. Change the text after a successful validation → stale result clears until new validation.
6. Open supported JPG and a test single-page PDF → preview. Reject multi-page/corrupt input. An image preview does not prove data extraction.
7. Restart app and confirm paste mode works with no API token or model.

If browser interaction is unavailable, report the exact tests not completed and supply manual reproduction steps. Do not report unverified interactions as passed.

## 12. Self-hosting and advanced-scope boundary

Section 9 shows the official [Patram model card](https://huggingface.co/bharatgenai/Patram1.5-7B) and the self-hosting Mermaid diagram conceptually. **Do not implement a direct inference client, hosted API mode, vLLM runtime, Docker deployment, API authentication, model download, or RAG pipeline for this task.** The name `patram_client.py` is retained for the recording script; it contains shared local validation logic, not a network client.

If the user later explicitly requests a separate extension, verify the actual endpoint, authentication, model ID, image representation, licensing and runtime requirements against their deployed service and official model card. Keep that extension opt-in and separately tested. No endpoint or GPU is needed for the required implementation. Do not alter the revised script or add a Section 9 app screen.

The more complex advanced document schemas are also out of scope for local business-rule validation; archive them and point users to the correct prompts and source ground truth. A future dedicated schema and tax-aware validator would be a separate task.

## 13. Recording runbook and completion report

1. Before recording, review Sections 1–6 of the DOCX and stage the advanced document pack and Mermaid workflows, but do not build application features for those demonstrations. For Section 7, prepare the three simpler matching images and fixture or response JSONs. If access to the real Playground is provided, run the exact prompt in fresh chats and save the actual raw responses separately; otherwise use the supplied synthetic fixture files and explicitly disclose this. Keep raw files unchanged.
2. In VS Code open the directory and show `pyproject.toml`, `patram_client.py`, `validate_response.py`, tests and fixtures.
3. Show `Invoice`, `LineItem`, `parse_invoice()` and `review_flags()`. Explain schema vs business checks.
4. Run `uv sync --locked`, the unit-test command and the three CLI commands for the correct provenance directory; show each status. If actual model responses differ, show and document that discrepancy instead of replacing them with a synthetic fixture without disclosure.
5. Only in Section 8 (22:00–24:00), launch Streamlit, repeat the same three cases in paste mode and download the draft. Say plainly: “We do not have a hosted API key; we copy JSON manually from the Playground into this local validator.” If using fixtures, describe them as synthetic. Do not call this live model extraction.
6. Explain that correct JSON formatting and consistent arithmetic do not establish invoice authenticity or perfect extraction.

**Definition of done:** all required files exist; UV generated an actual, reproducible lockfile; Python version is 3.13; unit tests pass; three CLI outputs match the specified statuses; the app launches and the three-case interaction plus malformed-input and export tests are verified. README includes exact run commands, fixture provenance, scope and limitations, the advanced pack location/filename mapping and the simple-vs-advanced schema boundary. The final project contains the complete advanced assets, 8 Mermaid workflows, latest script and this spec. No fabricated responses. No untracked secrets or sensitive invoice data.

Deliver the complete runnable project folder and a concise verification summary including actual test count, exact commands and exit statuses, what was tested in Streamlit, what was not, whether actual Playground responses were supplied, and any deviations. If verification fails, either fix and rerun or report the remaining blocker. Do not claim completion until the core acceptance criteria have been checked.

