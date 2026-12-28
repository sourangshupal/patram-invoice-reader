<h1 align="center">
  🧾 Patram 1.5 — Invoice Reader
</h1>

<p align="center">
  A tiny, fully-offline demo that turns <b>Patram Playground JSON</b> into a reviewed,<br>
  downloadable invoice draft — strict schema validation & exact decimal arithmetic.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.13-blue?logo=python&logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/pydantic-v2-e92063?logo=pydantic&logoColor=white" alt="Pydantic v2">
  <img src="https://img.shields.io/badge/streamlit-app-ff4b4b?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/uv-managed-6f42c1?logo=astral&logoColor=white" alt="uv managed">
  <img src="https://img.shields.io/badge/tests-62%20passing-brightgreen" alt="62 tests passing">
  <img src="https://img.shields.io/badge/API%20key-not%20required-success" alt="No API key required">
  <img src="https://img.shields.io/badge/network-offline%20at%20runtime-success" alt="Offline at runtime">
</p>

<p align="center">
  <a href="#-overview">🎯 Overview</a> •
  <a href="#-quickstart">⚡ Quickstart</a> •
  <a href="#-getting-the-json-manual-playground-step">🤖 Playground Prompt</a> •
  <a href="#-cli">💻 CLI</a> •
  <a href="#-streamlit-app">🖥️ App</a> •
  <a href="#-advanced-playground-demos-sections-46">📦 Advanced Demos</a> •
  <a href="#-fixture-provenance">⚠️ Provenance</a> •
  <a href="#-recording-runbook">🎬 Runbook</a>
</p>

---

## 🎯 Overview

Document AI demos usually stop at "the model returned JSON." This project shows the
guardrail pattern the recording builds end to end:

```text
🖼️ Invoice image
   └── 🤖 Patram Playground (MANUAL step — you copy the JSON; no API key exists)
        └── 🧾 Raw JSON  →  🛡️ Pydantic schema  →  🧮 deterministic checks
             └── 🖥️ Streamlit review  →  ⬇️ invoice_draft.json
```

- 🚫 **No OCR, no model calls, no database** — CPU-only, offline after `uv sync`.
- 🔒 **Strict Pydantic v2 schema** — rejects Markdown fences, duplicate keys, NaN/inf,
  currency signs, over-precision, booleans-as-numbers, impossible dates, extra keys.
- 🧮 **Exact `Decimal` arithmetic** — `quantity × unit_price`, line-total sums and
  `subtotal + tax` are checked against the *printed* values. Never floats; never
  silently "corrected."
- 🏷️ **Three statuses**: 🟢 `CHECKS_PASSED` · 🟠 `NEEDS_REVIEW` · 🔴 `INVALID_JSON_OR_SCHEMA`.

> 📌 **Critical limitation:** there is **no hosted Patram API key** for this demo. The
> Playground is used manually; JSON is pasted into this local app. No GPU, endpoint,
> or internet is needed at runtime. Streamlit appears only in script **Section 8**;
> Section 9 is a conceptual self-hosting explanation — there is deliberately **no API
> mode** in the app.

## ⚡ Quickstart

**Prerequisites:** [uv](https://docs.astral.sh/uv/) · Python 3.13 (or let uv install it)
· the first `uv sync` needs package access; afterwards everything runs offline.

```bash
cd patram-invoice-reader
uv python install 3.13   # if 3.13 is not installed yet
uv python pin 3.13
uv sync                  # or: uv sync --locked  to reproduce from uv.lock exactly
uv lock --check
uv run python --version  # expect 3.13.x
```

Run the offline test suite (62 tests — schema, parser, review logic, CLI, Streamlit
interactions, asset integrity, advanced-schema boundary):

```bash
uv run python -m unittest -v test_client.py test_live_responses.py test_app.py test_pack.py
```

Launch the app:

```bash
uv run streamlit run app.py   # then open http://localhost:8501
```

## 🤖 Getting the JSON (manual Playground step)

For each invoice image, open the Patram Playground in a **fresh chat**, attach the
image, and submit this exact prompt (also shown in the app's collapsed expander and
defined as `PROMPT` in `patram_client.py`):

```text
Read this fictional invoice. Return exactly one JSON object, without Markdown, with keys invoice_number, invoice_date, seller, purchase_order_number, currency, line_items (each with description, quantity, unit_price, line_total), subtotal, tax, grand_total, payment_status, and missing_or_unreadable (list of field names). Extract every row, use YYYY-MM-DD for the date, numeric amounts in INR, and PAID or UNPAID only if explicitly shown. Copy printed amounts exactly; do not recalculate or guess. Use null for missing or unreadable values.
```

Copy the raw JSON response. 🔐 Do not automate the Playground, scrape responses, or
treat its credits as hosted API access.

## 💻 CLI

Offline commands (**always available**; the fixtures are openly synthetic):

```bash
uv run python validate_response.py fixtures/invoice_clean.json
uv run python validate_response.py fixtures/invoice_blank_po.json
uv run python validate_response.py fixtures/invoice_bad_total.json
```

Recording-script commands — use only after saving genuine Playground captures to
these paths (see `responses/README.md`):

```bash
uv run python validate_response.py responses/invoice_clean.json
uv run python validate_response.py responses/invoice_blank_po.json
uv run python validate_response.py responses/invoice_bad_total.json
```

Expected output (exit code `0` for all three — passing *and* needing review are both
expected demo outcomes):

```text
CHECKS_PASSED
No review flags.

NEEDS_REVIEW
- Missing purchase order number.
- Model reported missing or unreadable: Purchase order no.

NEEDS_REVIEW
- Grand total mismatch: expected INR 2950.00, printed INR 2990.00, difference INR 40.00.
```

| Situation | Exit code | First line |
|---|---|---|
| ✅ Parsed — checks pass / need review | `0` | `CHECKS_PASSED` / `NEEDS_REVIEW` |
| 📄 Missing or unreadable file | `2` | friendly message on stderr (no traceback) |
| 🧨 Malformed JSON or schema error | `2` | `INVALID_JSON_OR_SCHEMA` |

`--draft` additionally prints the serialized draft JSON. The bad-total case preserves
the printed ₹2,990 in the draft and reports the calculated ₹2,950 — nothing is
silently fixed.

## 🖥️ Streamlit app

```bash
uv run streamlit run app.py   # open the printed URL, usually http://localhost:8501
```

**Mode:** the app is labelled **"Manual Playground JSON — No API Key Required"** with a
single `Paste Playground JSON` mode. There is no API mode, endpoint field or
extraction button — no calls leave your machine.

| 🗂️ Left — Source invoice | 🧾 Right — Extracted JSON |
|---|---|
| Optional PNG / JPG / single-page-PDF upload for a **visual preview only** (Pillow + PyMuPDF) | Paste the Playground JSON, upload a `.json` file, or load one of the three bundled demo fixtures |
| Multi-page, corrupt or unsupported files → friendly ⚠️ warning (multi-page advanced PDFs belong to the Playground demos, not this app) | Click the big **Validate invoice** button |
| Nothing written to disk · nothing OCR'd | Status + provenance + flags + draft + ⬇️ download below |

**Statuses:** 🟢 `CHECKS_PASSED` · 🟠 `NEEDS_REVIEW` (download stays enabled) ·
🔴 `INVALID_JSON_OR_SCHEMA` (no draft, no download, no crash).

**Details that matter:**

- 🏷️ **Provenance is always displayed** — *"Synthetic offline fixture: … (not a live
  model extraction)"*, *"Uploaded JSON file: … (manual paste, unverified)"* or
  *"Manually pasted JSON (unverified)"*.
- ⬇️ **Download draft JSON** exports the *extracted* values as `invoice_draft.json` —
  dates ISO, money as exact decimal **strings** (`"2950"`, never a float), nulls preserved.
- 🧹 **Stale results clear** when the JSON text *or* the source upload changes — old
  invoices never leak into new ones.
- ⚠️ In-app disclaimer: *Checks are structural and arithmetic; compare with the source
  document before using the draft.*

<!-- 💡 Recording tip: add a screenshot of the two-column UI here before publishing. -->

## 📦 Advanced Playground demos (Sections 4–6)

`Patram_Advanced_Challenge_Pack/` holds **11 fictional advanced documents** for the
Playground demonstrations. ⚠️ **These are not inputs for the local validator** — their
schemas are richer (discounts, tax-inclusive line totals, freight, round-off, nested
bills) and deliberately unsupported by the simple invoice schema. Attempting one
against the local validator is a schema error, by design.

| # | Document (`Patram_Advanced_Challenge_Pack/documents/`) | Challenge | Prompt · Answer key (`prompts/` · `ground_truth/`) |
|---|---|---|---|
| 01 | `01_dense_gst_invoice.png` | 16 rows, GST 5/12/18% | `01_dense_gst_invoice.txt` · `.json` |
| 02 | `02_multipage_corporate_invoice.pdf` | 26 rows over two pages | `02_…` |
| 03 | `03_hindi_english_invoice.png` | Code-mixed Hindi/English | `03_…` |
| 04 | `04_handwritten_style_invoice.png` | Simulated handwriting + PAID stamp | `04_…` |
| 05 | `05_degraded_scan_invoice.png` | Tilt, fold, noise, faint text | `05_…` |
| 06 | `06_mixed_document_bundle.pdf` | PO + invoice + delivery note packet | `06_…` |
| 07 | `07_discount_roundoff_mismatch.png` | Discounts, freight, round-off, **deliberate ₹75 error** | `07_…` |
| 08 | `08_obscured_invoice_missing_po.png` | Masked number, blank PO → both null | `08_…` |
| 09 | `09_electricity_utility_bill.pdf` ⭐ | Dense 2-page utility bill (main showcase) | `09_…` |
| 10 | `10_hospital_itemized_statement.pdf` | 28 itemized charges, insurer, deposits | `10_…` |
| 11 | `11_telecom_usage_bill.pdf` | Four services, 16 events, GST | `11_…` |

- 🖼️ The 5 PDFs ship ordered page renders in `page_images/` (`<name>_page_N.png`) for
  image-only environments — keep page order; don't claim a multi-page run when only
  single pages were sent.
- ❓ Follow-up Q&A demos: `FOLLOWUP_PROMPTS.md` + `Followup_Prompts_and_Answers.json`
  (read questions to the model only).
- 📋 Script timings and check values are in the advanced recording script
  (`docs/Patram_1.5_Advanced_Revised_Recording_Script.docx` — **kept locally,
  not in the public repo**, since it contains production links); the pack's own
  guide is `Patram_Advanced_Challenge_Pack/START_HERE.md`.

## ⚠️ Fixture provenance

> 🗝️ `fixtures/` holds **four synthetic answer-key JSONs** (`invoice_clean`,
> `invoice_blank_po`, `invoice_blank_po_canonical`, `invoice_bad_total`) — hand-built
> from the fictional images and `reference/`. They are **not Patram model outputs**.
> The blank-PO fixture deliberately uses the printed label `Purchase order no.` (with
> the canonical `purchase_order_number` variant supplied separately).
>
> 📥 `responses/` is for **genuine captured Playground JSON only** — save raw,
> unmodified outputs there under the three standard filenames; never copy synthetic
> files there or overwrite genuine captures. A malformed live output is preserved and
> reported as invalid, not repaired.
>
> 🧪 Ground-truth JSONs in the advanced pack are **authored source data**, not verified
> model responses. Compare actual Playground output against them; never upload them to
> the model or present them as model results.

## 🗂️ Project structure

```text
patram-invoice-reader/
├── .gitignore  .python-version  pyproject.toml  uv.lock   # uv-managed, lockfile real
├── README.md  VERIFICATION_REPORT.md  START_HERE.md  Rehearsal_Guide.txt  MANIFEST.sha256
├── patram_client.py            # 🧠 prompt, Pydantic models, parser, review flags
├── validate_response.py        # 💻 CLI around the shared functions
├── app.py                      # 🖥️ Streamlit review UI (paste mode only)
├── test_client.py              # ✅ unit tests + advanced-schema boundary tests
├── test_live_responses.py      # 🧪 regression tests on fixtures/ (historical name)
├── test_app.py                 # 🎭 Streamlit AppTest interaction/smoke tests
├── test_pack.py                # 📦 asset/manifest/workflow/docs integrity tests
├── assets/                     # 🖼️ six original fictional images
├── reference/                  # 📋 five source answer keys + visitor_chart.csv
├── fixtures/                   # 🗝️ four synthetic regression JSONs (+ README)
├── responses/                  # 📥 genuine captures only (+ README)
├── workflows/                  # 🔀 all eight Mermaid sources
├── docs/                       # 📄 updated implementation spec (script DOCX kept locally)
└── Patram_Advanced_Challenge_Pack/  # 📦 11 advanced Playground-demo documents
    ├── documents/  prompts/  ground_truth/  page_images/
    └── START_HERE.md  FOLLOWUP_PROMPTS.md  Followup_Prompts_and_Answers.json
```

### 📁 What's in each folder (and who needs it)

| Path | What's inside | You'll touch it for |
|---|---|---|
| `patram_client.py` | Extraction `PROMPT`, `LineItem`/`Invoice` models, `parse_invoice()`, `review_flags()`, `review_status()`, `draft_json()` | Section 7 walkthrough |
| `validate_response.py` | CLI wrapper around the same functions (exit 0/2) | Section 7 demo runs |
| `app.py` | Streamlit review UI, paste mode only | Section 8 demo |
| `test_client.py` · `test_live_responses.py` | Unit + regression tests on the four fixtures (the historical filename is kept so the recorded command works) | `uv run python -m unittest -v test_client.py test_live_responses.py` |
| `test_app.py` · `test_pack.py` | Streamlit interaction tests · asset/manifest/workflow/docs integrity tests | Full local verification |
| `assets/` | The six original fictional inputs: `invoice_clean.png`, `invoice_blank_po.png`, `invoice_bad_total.png`, `invoice_blurred_number.png`, `invoice_phone_photo.jpg`, `visitor_chart.png` | Sections 7–8 + optional demos |
| `reference/` | Five source answer keys (`expected_invoice_*.json`) + `visitor_chart.csv` — authored ground truth, not model output | Comparing captures in rehearsal |
| `fixtures/` | Four **synthetic** regression JSONs (clean, blank-PO printed label, blank-PO canonical label, bad total) + README | Offline CLI/app demos |
| `responses/` | README only until you save **genuine** Playground captures here (three standard filenames) | Recording with real model output |
| `workflows/` | The eight Mermaid sources (`01`–`08`), importable in Excalidraw | Sections 2, 3, 9 diagrams |
| `docs/` | The updated implementation spec; the recording-script DOCX is **kept locally** (contains production links) | Implementation reference |
| `Patram_Advanced_Challenge_Pack/documents/` | 11 advanced inputs (6 PNG, 5 PDF) — dense GST, multipage, bilingual, handwriting-style, degraded scan, mixed bundle, discount/round-off, obscured, electricity bill ⭐, hospital, telecom | Sections 4–6 Playground demos |
| `Patram_Advanced_Challenge_Pack/prompts/` | One full-schema extraction prompt per document | Pasted into fresh Playground chats |
| `Patram_Advanced_Challenge_Pack/ground_truth/` | Source-data answer JSON per document — compare, never upload | Rehearsal cross-checks |
| `Patram_Advanced_Challenge_Pack/page_images/` | Ordered PNG page renders for the 5 PDFs | Fallback when PDF upload is unavailable |
| `…/START_HERE.md` · `FOLLOWUP_PROMPTS.md` · `Followup_Prompts_and_Answers.json` | Pack guide · follow-up questions · expected answers | Rehearsal prep |
| `MANIFEST.sha256` | SHA-256 checksums for every supplied file (verified by `test_pack.py`) | Integrity checks |
| `START_HERE.md` · `Rehearsal_Guide.txt` | Handoff overview · original simple-invoice prompts and expected values | Orientation + rehearsal |
| `VERIFICATION_REPORT.md` | Machine-verified results (tests, CLI, Streamlit, assets, Mermaid) with PASS/NOT TESTED/BLOCKED statuses | Pre-recording checklist |
| `pyproject.toml` · `uv.lock` · `.python-version` | Dependencies (pydantic v2, streamlit, pillow, pymupdf) · real lockfile · `3.13` | `uv sync` / `uv sync --locked` |

## 🎬 Recording runbook (26-minute script)

The authoritative sequence is the advanced revised recording script
(`docs/Patram_1.5_Advanced_Revised_Recording_Script.docx` — kept locally, not in
the public repo, because it contains the production/tracking links).
Condensed:

1. **00:00–07:00 — intro, diagrams, Playground setup** — open the electricity bill
   and dense GST invoice; show Mermaid workflows from `workflows/` in Excalidraw.
2. **07:00–13:00 — advanced invoice tests** — fresh Chat per case; dense GST invoice
   full extraction (`prompts/01_…txt`), CSV reformat, payment-method abstention,
   obscured invoice (`08`), discount/round-off with deliberate ₹75 mismatch (`07`).
3. **13:00–19:00 — complex documents** — degraded scan (`05`), bilingual invoice
   (`03`), electricity bill Q&A (`09`, main showcase).
4. **19:00–22:00 — Section 7, Python validation** — `uv sync`; run the unittest
   command; run the three `validate_response.py` commands. If genuine responses were
   captured to `responses/`, use those paths and report the ACTUAL results; otherwise
   use the `fixtures/` commands and say on camera that the demo uses synthetic sample
   data. Show `Invoice`/`LineItem`/`parse_invoice()`/`review_flags()` in VS Code.
5. **22:00–24:00 — Section 8, Streamlit (only now)** — `uv run streamlit run app.py`;
   select `Paste Playground JSON`; repeat the three image+JSON pairs; download a
   draft for each; finish with one malformed-JSON paste (red status, no download).
6. **24:00–26:00 — self-hosting & conclusion** — model card + `07_Self_Hosted_Patram.mmd`
   conceptually only; wrap up with the disclaimer.

Pre-flight checklist: `uv sync --locked` → full unittest suite → three CLI cases →
boot Streamlit and verify preview, validation, invalid-JSON handling and draft
download. Full machine-verified results: [`VERIFICATION_REPORT.md`](VERIFICATION_REPORT.md).

## 🚧 Limitations

- 🧷 Paste mode only — no hosted API mode, no self-hosted inference client, no GPU,
  no Docker, per spec. `patram_client.py` is local validation logic, not a network client.
- 🖼️ Uploads are previews; an image preview does not prove data extraction.
- 📊 Advanced documents use richer schemas — extending the validator for discounts,
  tax-inclusive lines, freight or round-off is a separate, explicit task.
- 📦 Python 3.13 · Pydantic v2 · Streamlit · Pillow · PyMuPDF · uv. No pandas,
  LangChain, OpenAI SDK, databases or background workers.

---

<p align="center">
  Built for a 🎥 YouTube tutorial · All data fictional ·
  <b>Checks are structural and arithmetic — compare with the source document.</b>
</p>
