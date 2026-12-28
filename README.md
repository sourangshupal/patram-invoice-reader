<h1 align="center">
  🧾 Patram 1.5 — Invoice Reader
</h1>

<p align="center">
  A tiny, fully-offline demo that turns <b>Patram Playground JSON</b> into a reviewed,<br>
  downloadable invoice draft — with strict schema validation & exact decimal arithmetic.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.13-blue?logo=python&logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/pydantic-v2-e92063?logo=pydantic&logoColor=white" alt="Pydantic v2">
  <img src="https://img.shields.io/badge/streamlit-app-ff4b4b?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/uv-managed-6f42c1?logo=astral&logoColor=white" alt="uv managed">
  <img src="https://img.shields.io/badge/tests-54%20passing-brightgreen" alt="54 tests passing">
  <img src="https://img.shields.io/badge/network-offline%20at%20runtime-success" alt="Offline at runtime">
</p>

<p align="center">
  <a href="#-quickstart">⚡ Quickstart</a> •
  <a href="#-getting-the-json-manual-playground-step">🤖 Playground Prompt</a> •
  <a href="#-cli">💻 CLI</a> •
  <a href="#-streamlit-app">🖥️ App</a> •
  <a href="#-advanced-demo-pack-sections-46">📦 Advanced Pack</a> •
  <a href="#-fixture-provenance-important">⚠️ Provenance</a> •
  <a href="#-what-the-checks-do-and-dont-do">🧠 How It Works</a> •
  <a href="#-recording-instructions">🎬 Recording</a>
</p>

---

## ✨ Why this project?

Large vision models can read invoices, but their JSON is only as trustworthy as your ability to **check** it. This tutorial project shows a practical guardrail pattern:

```text
🖼️ Invoice image
   └── 🤖 Patram Playground (manual step — you copy the JSON)
        └── 🧾 Raw JSON  →  🛡️ Pydantic schema  →  🧮 deterministic checks
             └── 🖥️ Streamlit review  →  ⬇️ invoice_draft.json
```

- 🚫 **No OCR, no model calls, no database, no network at runtime** — CPU-only, runs anywhere.
- 🔒 **Strict schema** — rejects Markdown fences, duplicate keys, NaN/inf, currency signs, over-precision, booleans-as-numbers, impossible dates.
- 🧮 **Exact `Decimal` arithmetic** — `quantity × unit_price`, line-total sums, and `subtotal + tax` are checked against the *printed* values; never floats.
- ⬇️ **Draft export** — downloads the *extracted* values (money as decimal strings, e.g. `"2950"`), never silently "corrected" figures.

> 📌 All invoice data in this repo is **fictional**, made for a YouTube tutorial.

## ⚡ Quickstart

**Prerequisites:** [uv](https://docs.astral.sh/uv/) · Python 3.13 (or let uv install it) · the first `uv sync` needs package access; after that, everything runs offline.

```bash
cd patram-invoice-reader
uv python install 3.13   # if 3.13 is not installed yet
uv python pin 3.13
uv sync                  # or: uv sync --locked  to reproduce from uv.lock exactly
uv lock --check
uv run python --version  # expect 3.13.x
```

Run the test suite (54 tests — schema, parser, review logic, CLI, Streamlit interactions, and pack integrity):

```bash
uv run python -m unittest -v test_client.py test_live_responses.py test_app.py test_pack.py
```

Launch the app:

```bash
uv run streamlit run app.py   # then open http://localhost:8501
```

## 🤖 Getting the JSON (manual Playground step)

For each invoice image, open the Patram Playground in a **fresh chat**, attach the image, and submit this exact prompt:

```text
Read this fictional invoice. Return exactly one JSON object, without Markdown, with keys invoice_number, invoice_date, seller, purchase_order_number, currency, line_items (each with description, quantity, unit_price, line_total), subtotal, tax, grand_total, payment_status, and missing_or_unreadable (list of field names). Extract every row, use YYYY-MM-DD for the date, numeric amounts in INR, and PAID or UNPAID only if explicitly shown. Copy printed amounts exactly; do not recalculate or guess. Use null for missing or unreadable values.
```

Copy the raw JSON response and paste it into the app (or save it to a file for the CLI).
🔐 Do not automate the Playground or treat its credits as hosted API access.

> 💡 The app also shows this prompt in a collapsed **extraction prompt** expander, so you always have it at hand while recording.

## 💻 CLI

```bash
uv run python validate_response.py responses/invoice_clean.json
uv run python validate_response.py responses/invoice_blank_po.json
uv run python validate_response.py responses/invoice_bad_total.json
```

Expected output (exit code `0` for all three — passing *and* needing review are both expected demo outcomes):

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

Use `--draft` to also print the serialized draft JSON underneath the flags.

## 🖥️ Streamlit app

```bash
uv run streamlit run app.py   # open the printed URL, usually http://localhost:8501
```

| 🗂️ Left — Source invoice | 🧾 Right — Extracted JSON |
|---|---|
| Optional PNG / JPG / single-page-PDF upload for a **visual preview only** (Pillow + PyMuPDF) | Paste the Playground JSON, upload a `.json` file, or load one of the three bundled demo fixtures |
| Multi-page, corrupt or unsupported files → friendly ⚠️ warning | Click the big **Validate invoice** button |
| Nothing written to disk · nothing OCR'd | Result + draft JSON + ⬇️ download appear below |

**Mode:** the app is labelled **"Manual Playground JSON — No API Key Required"** and ships with a single mode, `Paste Playground JSON` — there is no API mode, and no calls leave your machine.

**Statuses:**

- 🟢 `CHECKS_PASSED` — schema valid, no review flags.
- 🟠 `NEEDS_REVIEW` — schema valid, but flags exist; **Download draft JSON stays enabled**.
- 🔴 `INVALID_JSON_OR_SCHEMA` — no draft, no download, no crash.

**Details that matter:**

- ⬇️ **Download draft JSON** exports the *extracted* values as `invoice_draft.json` — dates as ISO strings, money as exact decimal **strings** (`"2950"`, never a float), nulls preserved.
- 🧹 Editing the JSON **clears the stale result** until you validate again — old invoices never leak into new ones.
- 🏷️ The fixture selectbox is clearly labelled **offline sample, not a live extraction**.
- ⚠️ Disclaimer shown in-app: *Checks are structural and arithmetic; compare with the source document before using the draft.*

<!-- 💡 Recording tip: add a screenshot of the two-column UI here before publishing the video. -->

## 📦 Advanced demo pack (Sections 4–6)

`Patram_Advanced_Challenge_Pack/` ships **11 fictional advanced documents** for
the Patram Playground demonstrations in the recording script — **Playground
material only**; their richer schemas (discounts, tax-inclusive line totals,
freight, round-off, nested bills) are **deliberately not** forced into the
simple invoice validator, which stays minimal for Sections 7–8.

| # | Document | Challenge | Prompt · Answer key |
|---|---|---|---|
| 01 | `documents/01_dense_gst_invoice.png` | 16 rows, several GST rates, dense fields | `prompts/01_…txt` · `ground_truth/01_…json` |
| 02 | `documents/02_multipage_corporate_invoice.pdf` | 26 rows over two pages; repeated headers | `prompts/02_…` · `ground_truth/02_…` |
| 03 | `documents/03_hindi_english_invoice.png` | Code-mixed Hindi/English descriptions | `prompts/03_…` · `ground_truth/03_…` |
| 04 | `documents/04_handwritten_style_invoice.png` | Simulated handwritten form and PAID stamp | `prompts/04_…` · `ground_truth/04_…` |
| 05 | `documents/05_degraded_scan_invoice.png` | Tilt, fold, scan noise and faint text | `prompts/05_…` · `ground_truth/05_…` |
| 06 | `documents/06_mixed_document_bundle.pdf` | Purchase order + invoice + delivery note packet | `prompts/06_…` · `ground_truth/06_…` |
| 07 | `documents/07_discount_roundoff_mismatch.png` | Discounts, freight, round-off, intentional ₹75 error | `prompts/07_…` · `ground_truth/07_…` |
| 08 | `documents/08_obscured_invoice_missing_po.png` | Masked identifier, blank PO, no payment status | `prompts/08_…` · `ground_truth/08_…` |
| 09 | `documents/09_electricity_utility_bill.pdf` | Dense utility bill: meter, tariffs, 12-month history | `prompts/09_…` · `ground_truth/09_…` |
| 10 | `documents/10_hospital_itemized_statement.pdf` | 28 itemized charges, insurer approval, deposits | `prompts/10_…` · `ground_truth/10_…` |
| 11 | `documents/11_telecom_usage_bill.pdf` | Four services, 16 chargeable events, GST | `prompts/11_…` · `ground_truth/11_…` |

- 🖼️ The PDFs also ship as individual page renders under `page_images/` (`<name>_page_N.png`) for environments that only accept image input — keep page order.
- ❓ Follow-up Q&A demos: `FOLLOWUP_PROMPTS.md` (questions) and `Followup_Prompts_and_Answers.json` (answers — read questions to the model only).
- 🗝️ Ground truths are **authored source data, not Patram responses** — compare actual Playground output against them; never upload them to the model or present them as model results. See the pack's `START_HERE.md`.
- 📋 `reference/` holds the original pack's expected JSONs (`expected_invoice_*.json`) and `visitor_chart.csv` for the Section 7 comparison step and the optional phone-photo/blurred/chart demos.

## ⚠️ Fixture provenance (important)


> 🗝️ The files in `responses/` — and the tests in `test_live_responses.py` — use **synthetic answer-key fixtures** built from the fictional invoice images and the expected source data in the original bundle's `reference/` folder.
>
> They are **not** actual Patram Playground model outputs — no live responses were available when this project was created. The filename `test_live_responses.py` is kept for command compatibility with the tutorial script.

When you capture genuine Playground responses: save them as **new files** (don't overwrite these fixtures silently) and add regression tests alongside the existing ones.

🔍 The blank-PO fixture's `missing_or_unreadable` list deliberately uses the printed label **`Purchase order no.`** (as reported in the revised recording script) to prove the validator accepts printed labels, not just schema keys; the canonical `purchase_order_number` variant is tested as well.

## 🧠 What the checks do (and don't do)

`patram_client.py` is the single implementation shared by the CLI and the app:

**1️⃣ Schema (`parse_invoice`, Pydantic v2)**

| 🛡️ Rule | 🔎 Example of rejection |
|---|---|
| Exact object shape, `extra="forbid"` | unknown keys at root or in a line item |
| Money: `Decimal`, ≥ 0, ≤ 2 dp, finite | `₹450`, `"1,000"`, `450.999`, `-1`, `NaN`, `Infinity`, `true` |
| Dates: ISO `YYYY-MM-DD` | `2026-13-45`, `15/12/2026` |
| Literals | `currency` must be `INR`; `payment_status` must be `PAID`/`UNPAID`/`null` |
| Quantities: positive integers | `1.5`, `true` |
| JSON hygiene | duplicate keys, Markdown fences, top-level arrays, nonfinite literals |

**2️⃣ Business checks (`review_flags`)** — plain-English flags in stable order:

1. ❓ Missing/blank required values (header fields, per-row fields, empty `line_items`).
2. ✖️ Per-row `quantity × unit_price` vs printed line total (with row number, expected, printed, difference).
3. ➕ Sum of printed line totals vs printed subtotal.
4. 🧾 `subtotal + tax` vs printed grand total (absolute difference in INR, exact `Decimal` math).
5. 📣 One flag per model-reported missing/unreadable label, using the label **verbatim**.

🚫 Missing operands are flagged as *missing* — the checks never fabricate numbers or report a false arithmetic pass.

> 🚨 Passing checks is **not** accounting approval. It does not prove the invoice is authentic or that every field was extracted correctly — it only means the extraction is internally consistent. Always compare with the source document.

## 🗂️ Project layout

```text
patram-invoice-reader/
├── .gitignore
├── .python-version            # 3.13
├── pyproject.toml             # pydantic v2 · streamlit · pillow · pymupdf
├── uv.lock                    # real, reproducible lockfile (never hand-written)
├── README.md                  # you are here 👋
├── patram_client.py           # 🧠 prompt, Pydantic models, parser, review flags
├── validate_response.py       # 💻 CLI around the shared functions
├── app.py                     # 🖥️ Streamlit review UI
├── test_client.py             # ✅ unit tests (schema, parser, checks, CLI)
├── test_live_responses.py     # 🧪 regression tests on responses/ (synthetic fixtures)
├── test_app.py                # 🎭 Streamlit AppTest interaction/smoke tests
├── test_pack.py               # 📦 advanced-pack + reference integrity tests
├── assets/                    # 🖼️ six fictional source images
├── responses/                 # 🗝️ three synthetic answer-key fixtures
├── reference/                 # 📋 original pack expected JSONs + chart CSV
├── docs/                      # 📄 recording script, implementation spec, 8 Mermaid workflows
└── Patram_Advanced_Challenge_Pack/  # 📦 11 advanced Playground-demo documents
    ├── documents/  prompts/  ground_truth/  page_images/
    ├── START_HERE.md  FOLLOWUP_PROMPTS.md  Followup_Prompts_and_Answers.json
```

## 🎬 Recording instructions

The full, approved script is in [`docs/Patram_1.5_Advanced_Revised_Recording_Script.md`](docs/Patram_1.5_Advanced_Revised_Recording_Script.md) (edition 28 Dec 2026; the Google Doc remains canonical). Condensed flow:

1. **Sections 4–6 — Playground demos (advanced pack).** In fresh Chat sessions, attach one document from `Patram_Advanced_Challenge_Pack/documents/` at a time and use the matching prompt from `prompts/` (short prompts are printed in the script). Compare actual responses with `ground_truth/` — never upload answer keys to the model. If PDF upload is unavailable, use the `page_images/` page renders in order and say so on camera.
2. **Before Section 7 — capture real JSON.** Run the simple-invoice prompt from this README in three fresh Playground chats against `assets/invoice_clean.png`, `invoice_blank_po.png`, `invoice_bad_total.png`; save the unmodified JSON objects as `responses/invoice_*.json` and compare with `reference/expected_*.json`. If real captures are unavailable, keep the bundled synthetic fixtures and **say on camera that the local demonstration uses synthetic fixtures** — never present them as live model output.
3. **Section 7 — validation.** `uv sync`, run the unittest suite, then the three `validate_response.py` commands: clean → `CHECKS_PASSED`, blank PO → `NEEDS_REVIEW` (missing PO), bad total → `NEEDS_REVIEW` (printed ₹2,990 vs calculated ₹2,950, difference ₹40).
4. **Section 8 — Streamlit.** `uv run streamlit run app.py`, select the `Paste Playground JSON` mode, and repeat the three image+JSON pairs: upload the PNG on the left, paste/load the JSON on the right, click **Validate invoice**, show the status, flags, and download a draft for each case. Finish with one malformed-JSON paste (red `INVALID_JSON_OR_SCHEMA`, no download).
5. **Wrap-up.** The checks are structural and arithmetic only — passing is not accounting approval, and the advanced JSON belongs to richer schemas outside this minimal validator.

Pre-flight checklist: `uv sync --locked` → full unittest suite → three CLI cases → boot Streamlit and verify preview, validation, invalid-JSON handling, and the draft download.

## 🚧 Scope and limitations

- 🧷 **Paste mode only** — there is deliberately no self-hosted Patram API mode (Section 9 of the script). The app never performs OCR or model inference.
- 🖼️ Uploads are previews; an image preview does not prove data extraction.
- 📊 The blurred-number and phone-photo images are supplementary Playground demos — their optional JSON can be pasted through the same validator; there is no separate chart reader.
- 📦 Python 3.13 · Pydantic v2 · uv. No pandas, LangChain, OpenAI SDK, Docker, or cloud deployment.
- 🧾 Advanced-pack documents use richer, document-specific schemas for Playground demos only — extending the validator for discounts, tax-inclusive lines, freight or round-off would be a separate, explicit exercise.

---

<p align="center">
  Built for a 🎥 YouTube tutorial · All data fictional ·
  <b>Checks are structural and arithmetic — compare with the source document.</b>
</p>
