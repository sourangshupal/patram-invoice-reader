# VERIFICATION REPORT — Patram 1.5 Invoice Reader

**Date:** 2026-12-28 · **Environment:** macOS (Apple Silicon), uv 0.13.16, CPython 3.13.18
**Basis:** `Patram_Advanced_Invoice_Reader_Implementation_Spec.md` (handoff ZIP, supersedes earlier spec) and `Patram_1.5_Advanced_Revised_Recording_Script.docx` (26-minute edition, 28 Dec 2026).

Statuses: **PASS** · **FAIL** · **NOT TESTED** · **BLOCKED** — no unexecuted check is marked passed.

## 1. Summary of changes

The existing project was updated in place to match the handoff ZIP and the updated spec:

- **Reorganized to the spec's layout:** synthetic regression files moved from `responses/` to the new **`fixtures/`** (now 4 files, incl. new `invoice_blank_po_canonical.json`); `responses/` now holds only its README for genuine captures; the 8 Mermaid workflows moved from `docs/workflows/` to root **`workflows/`**; `docs/` now contains the updated spec and the latest recording-script DOCX (superseded files removed); handoff root files (`START_HERE.md`, `Rehearsal_Guide.txt`, `MANIFEST.sha256`) added.
- **App (`app.py`):** loads demo fixtures from `fixtures/`; always displays JSON provenance (synthetic fixture / uploaded file / manual paste); validation results now also invalidate when the **source upload changes** (previously text-only). Mode label "Manual Playground JSON — No API Key Required" and single `Paste Playground JSON` mode retained. No API mode added.
- **Validator (`patram_client.py`, `validate_response.py`):** unchanged — already matched the spec's data contract and checks.
- **Tests:** paths updated; new advanced-schema boundary tests (advanced ground truths rejected by the simple parser, no draft); new app tests (provenance display, stale-clear on upload swap); new pack tests (manifest SHA-256 verification, four-fixture check, genuine-captures-only `responses/` check, workflow syntax headers, docs presence).

## 2. Files

**Created:** `fixtures/` (4 JSON + README) · `responses/README.md` · `workflows/` (moved) · `docs/Patram_Advanced_Invoice_Reader_Implementation_Spec.md` · `docs/Patram_1.5_Advanced_Revised_Recording_Script.docx` (see note below) · `START_HERE.md` · `Rehearsal_Guide.txt` · `MANIFEST.sha256` · `test_pack.py` (new module) · `VERIFICATION_REPORT.md`

**Modified:** `app.py` (fixture path, provenance, stale-clear on upload change) · `test_client.py` (paths, advanced boundary tests) · `test_live_responses.py` (paths, canonical fixture) · `test_app.py` (paths, provenance + upload-swap tests) · `README.md` (rewritten per spec §14) · `.gitignore` (pack zip entry, from previous commit)

**Removed:** `responses/invoice_{clean,blank_po,bad_total}.json` (moved to `fixtures/`, provenance separation) · `docs/Patram_Invoice_Reader_Implementation_Spec.md` and `docs/Patram_1.5_Advanced_Revised_Recording_Script.md` (superseded by the updated spec and the official DOCX). No user-created files or genuine model responses existed or were harmed.

**Repo hygiene follow-up (same day):** `docs/Patram_1.5_Advanced_Revised_Recording_Script.docx` was removed from version control and added to `.gitignore` — it stays in the local working copy but is not pushed, because its embedded hyperlinks include the internal production/tracking links and two internal Google Docs. The `test_pack.py` docs test skips gracefully when the DOCX is absent, so a fresh public clone still passes the full suite.

## 3. Dependency & environment verification

| Check | Command | Result |
|---|---|---|
| Locked sync | `uv sync --locked` | **PASS** (48 packages resolved, 47 installed, no changes) |
| Lockfile genuine | `uv lock --check` | **PASS** |
| Python version | `uv run python --version` | **PASS** — Python 3.13.18 (spec: 3.13) |
| Dependency additions | — | **PASS** — none needed; stack unchanged (pydantic v2, streamlit, pillow, pymupdf; stdlib unittest/Decimal/argparse) |

## 4. Unit tests

Command: `uv run python -m unittest -v test_client.py test_live_responses.py test_app.py test_pack.py`

| Module | Tests | Result |
|---|---|---|
| test_client.py | 33 | **PASS** (schema, parser, malformed/duplicate/fenced JSON, invalid values, all arithmetic flags, null operands, precision 0.10+0.20=0.30, draft round-trip, CLI exit codes, advanced-schema boundary) |
| test_live_responses.py | 4 | **PASS** (clean pass; blank-PO printed label; blank-PO canonical label from file; bad total ₹40 with 2990 preserved) |
| test_app.py | 13 | **PASS** (three cases, malformed/empty input, download presence/absence, string-typed money, JPG + single-page PDF preview, multi-page/corrupt rejection, fixture selectbox, provenance, stale-clear on text edit **and** on upload swap, paste mode without credentials) |
| test_pack.py | 12 | **PASS** (77/77 manifest SHA-256, 11 documents open, prompts, ground truths, page-image coverage, follow-up files, 4 fixtures, responses/ genuine-only, reference files, workflow headers, docs presence) |
| **Total** | **62** | **PASS — `Ran 62 tests … OK`, exit 0** |

## 5. CLI demonstrations

| Command | Output (first line) | Exit | Result |
|---|---|---|---|
| `uv run python validate_response.py fixtures/invoice_clean.json` | `CHECKS_PASSED` + "No review flags." | 0 | **PASS** |
| `uv run python validate_response.py fixtures/invoice_blank_po.json` | `NEEDS_REVIEW` — missing PO + model-reported `Purchase order no.` | 0 | **PASS** |
| `uv run python validate_response.py fixtures/invoice_bad_total.json` | `NEEDS_REVIEW` — expected 2950.00 / printed 2990.00 / difference 40.00 | 0 | **PASS** |
| missing file / malformed JSON (temp files) | friendly message / `INVALID_JSON_OR_SCHEMA`, no traceback | 2 | **PASS** (covered in unit tests) |

Recording-path variants (`responses/…`) intentionally have no files yet — no genuine captures exist. The recording uses the `fixtures/` commands with an on-camera synthetic-data disclosure, per script §7.

## 6. Streamlit verification

- Boot: `uv run streamlit run app.py` → `http://localhost:8501/healthz` HTTP 200 (**PASS**, run twice including after final app changes).
- Interactions: all 9 spec §11 scenarios verified programmatically via Streamlit's `AppTest` harness in `test_app.py` — clean upload+paste → green with both line items and `"grand_total": "2950"` string in the downloadable draft; blank PO → orange, null PO preserved, download enabled; bad total → orange, difference INR 40.00, exported 2990 intact; malformed JSON → red, no download, no crash; JPG + generated single-page PDF preview; multi-page PDF and corrupt file rejected with warnings; stale results clear on text edit **and** on source-upload change; fresh app runs paste mode with no token/model; mode selectbox offers exactly `Paste Playground JSON`; provenance caption rendered. (**PASS**)
- Real-browser click-through (human): **NOT TESTED** — AppTest drives the actual script/widgets; manual browser pass is a pre-recording step (steps in README §Streamlit).

## 7. Advanced asset verification

- **Manifest:** `MANIFEST.sha256` — 77/77 files verified by SHA-256, including all pack documents, prompts, ground truths, page images, assets, reference, workflows, spec and DOCX. **PASS**
- **Documents:** all 11 open successfully — 6 PNG via Pillow, 5 PDF via PyMuPDF with page counts 02=2, 06=3, 09=2, 10=2, 11=2. Names match the revised script. **PASS**
- **Prompts / ground truths:** 11 prompts present, non-empty, basename-matched; 11 ground truths valid JSON, `missing_or_unreadable` present (packet schema for 06). Follow-up files' keys/sections match the 11 documents. **PASS**
- **Page-image fallbacks:** 11 PNGs present, ordered `_page_1…N`, covering every PDF. **PASS**
- **Value consistency (programmatic + visual):** 01 = 16 lines, GST summary 5/12/18%, taxable 44,421, tax 7,179.06, grand 51,600.06, PAID, method null — matches invoice image. 02 = 26 rows, final total 86,769.96. 03 = 12 bilingual rows (लोहे के नट / Steel nuts … कागज / Paper pack) — matches image. 05 = BL-26-8792, 45,539.58 — readable on the degraded scan. 07 = printed 63,017.50 vs computed 62,942.50, **deliberate ₹75 discrepancy retained**. 08 = invoice number masked, PO blank → both null (confirmed on image). 09 = due 50,974.98 / early 50,794.98 / late 51,234.98, May 2026 4,050 kWh max, peak 1,050 kWh, total 3,110 kWh, consumer GSTIN absent, demo-only QR — matches page renders. 10 = 28 charges, balance_due 12,120. 11 = current 5,116.48, due 5,496.48. **PASS**
- **Advanced → simple validator boundary:** 01 and 09 ground truths rejected with schema errors, no draft. **PASS**

## 8. Mermaid workflows

All 8 files present and parsed/rendered to SVG successfully by `@mermaid-js/mermaid-cli` (real syntax validation, 8/8). **PASS**
Excalidraw import compatibility: **NOT TESTED** (no Excalidraw available offline; files use standard `flowchart` syntax, which Excalidraw's Mermaid import supports). Open each in Excalidraw during rehearsal.

## 9. Playground verification

**BLOCKED** — no Playground access in this environment. No live inference was executed or claimed. Offline asset/ground-truth verification (§7) is complete. During rehearsal: run each Section 4–6 prompt in a fresh Chat, compare actual responses with `ground_truth/`, save raw captures to `responses/`, and report actual results — including any discrepancies.

## 10. Known limitations

- `responses/` contains no genuine captures yet; Section 7's recording must either use them (if captured in rehearsal) or the synthetic fixtures with explicit on-camera disclosure.
- Browser-level human click-through of Streamlit not executed (AppTest covers widget-level interactions).
- Excalidraw import of workflows not executed.
- Advanced document schemas are intentionally unsupported by the local validator (separate future task if ever requested).

## 11. Remaining manual steps before recording

1. Rehearse Sections 4–6 prompts in the Playground; verify PDF upload/page order; save raw JSON + screenshots; compare with answer keys.
2. Capture the three simple-invoice Playground responses (Section 7 prompt) into `responses/`, or plan the synthetic-fixture disclosure line.
3. Open the 8 workflows in Excalidraw; confirm disclosure/tracking-link details with the Patram team.
4. Manual browser pass of the Streamlit flow (5 minutes; steps in README).
5. Confirm `uv sync --locked` + full suite + three CLI cases on the recording machine.

**Conclusion:** all offline acceptance criteria from the updated specification pass (62/62 tests, 3/3 CLI cases, Streamlit verified without an API key, assets/manifest/workflows/docs verified, advanced boundary enforced). The project is ready for rehearsal and recording, subject to the manual Playground steps in §9/§11.
