# Patram 1.5 — Advanced coding agent handoff

## Agent instruction (read this first)

Implement or update the existing minimal invoice-reader project according to **Patram_Advanced_Invoice_Reader_Implementation_Spec.md**. Read recording_context/Patram_1.5_Advanced_Revised_Recording_Script.docx for the exact latest recording sequence. Do not change the script or images. The handoff is an implementation brief, not a completed runnable app.

Build the smallest maintainable working Python 3.13 + UV + Pydantic + Streamlit project. Generate a real uv.lock, run the specified unit tests, three CLI cases and UI interaction/export checks. Report real test results, any blockers and fixture provenance. Do not implement a live inference client: there is no hosted API key. The required app consumes manually pasted Playground JSON or clearly labelled synthetic fixtures, validates locally and downloads a draft JSON.

## Folder map

| Path | Contents and intended use |
|---|---|
| Patram_Advanced_Invoice_Reader_Implementation_Spec.md | Updated, complete implementation and verification contract |
| recording_context/ | Latest 16-page advanced revised Word script (26-minute roadmap) |
| Patram_Advanced_Challenge_Pack/documents/ | 11 advanced input documents, including dense electricity bill |
| Patram_Advanced_Challenge_Pack/prompts/ | 11 full-schema copy-ready prompts |
| Patram_Advanced_Challenge_Pack/ground_truth/ | 11 matching source-data JSON answer keys |
| Patram_Advanced_Challenge_Pack/page_images/ | 11 PNG page fallbacks for five PDFs |
| Patram_Advanced_Challenge_Pack/FOLLOWUP_PROMPTS.md | Short follow-up questions |
| Patram_Advanced_Challenge_Pack/Followup_Prompts_and_Answers.json | Expected source answers for follow-up questions |
| assets/ | Six original invoice/photo/chart demo inputs |
| reference/ | Original five expected invoice JSONs and chart CSV |
| fixtures/ | Four synthetic regression JSON files (three core cases plus canonical missing-PO variant) |
| responses/ | Placeholder for genuine raw responses; none supplied |
| Rehearsal_Guide.txt | Original simple extraction prompt and optional tests |
| workflows/ | Eight original Mermaid sources, ready for Excalidraw import |
| MANIFEST.sha256 | SHA-256 checksums of all packaged files except the manifest itself |

## Scope for the video

- Sections 1–6: demonstrate advanced documents in the Playground; no new app features.
- Section 7: validate the three original simple invoices using Python and Pydantic.
- Section 8: run Streamlit in Paste Playground JSON mode without any API key or GPU.
- Section 9: show official model card and optional conceptual self-hosting diagram only.

The advanced files are intentionally not compatible with the simple validator. Their document-specific schemas/discounts/tax/rounding rules are outside the implementation scope. All document data are fictional; every included answer key or fixture is synthetic, not a verified model response. The dense electricity bill is the main showcase, but the local app retains the original three invoices.

No application code or lockfile is included because the coding agent must implement and verify those in the user's project. The latest spec supersedes the earlier one; older recording scripts and duplicate older advanced packs are not included.
