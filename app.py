"""Patram 1.5 — Invoice Reader (Streamlit demo app).

Paste mode only: the user copies the JSON they obtained manually from the
Patram Playground, pastes it here, and the app runs the shared deterministic
validator. No OCR, no model calls, no network access at runtime.
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import pymupdf
import streamlit as st
from PIL import Image

from patram_client import PROMPT, draft_json, parse_invoice, review_flags, review_status

ASSETS_DIR = Path(__file__).parent / "assets"
FIXTURES_DIR = Path(__file__).parent / "fixtures"
FIXTURE_NAMES = [
    "invoice_clean.json",
    "invoice_blank_po.json",
    "invoice_bad_total.json",
]
DISCLAIMER = (
    "Checks are structural and arithmetic; compare with the source document "
    "before using the draft."
)

st.set_page_config(page_title="Patram 1.5 — Invoice Reader", layout="wide")

st.title("Patram 1.5 — Invoice Reader")

st.selectbox(
    "Mode",
    options=["Paste Playground JSON"],
    key="mode",
    help=(
        "Manual Playground JSON — No API Key Required. Paste the JSON you "
        "copied from the Patram Playground; this app makes no model calls."
    ),
)
st.caption(
    "Manual Playground JSON — No API Key Required. Paste the JSON you copied "
    "from the Patram Playground and validate it against the schema and "
    "arithmetic checks. No model calls are made by this app."
)

with st.expander("Extraction prompt used in the Patram Playground"):
    st.code(PROMPT, language=None)


def render_uploaded_invoice(uploaded) -> None:
    """Preview an uploaded PNG/JPG/PDF. Friendly warnings, never a crash."""
    if uploaded is None:
        return
    name = uploaded.name.lower()
    data = uploaded.getvalue()
    try:
        if name.endswith(".pdf"):
            with pymupdf.open(stream=data, filetype="pdf") as doc:
                if doc.page_count != 1:
                    st.warning(
                        f"Only single-page PDFs are supported; this file has "
                        f"{doc.page_count} pages. No preview shown."
                    )
                    return
                pix = doc[0].get_pixmap(dpi=120)
                st.image(pix.tobytes("png"), caption=uploaded.name)
        elif name.endswith((".png", ".jpg", ".jpeg")):
            image = Image.open(io.BytesIO(data))
            st.image(image, caption=uploaded.name)
        else:
            st.warning("Unsupported file type. Upload a PNG, JPG/JPEG or PDF.")
    except Exception as exc:  # corrupt file or undecodable bytes
        st.warning(f"Could not preview {uploaded.name!r}: {exc}")


def _on_fixture_change() -> None:
    """Load a bundled demo fixture into the text area (offline sample data)."""
    choice = st.session_state["fixture_choice"]
    if choice != "— none —":
        st.session_state["json_text"] = (FIXTURES_DIR / choice).read_text(
            encoding="utf-8"
        )
        st.session_state["json_provenance"] = (
            f"Synthetic offline fixture: {choice} (not a live model extraction)"
        )
        st.session_state["fixture_choice"] = "— none —"


def _on_json_upload() -> None:
    """Copy an uploaded JSON file's contents into the text area."""
    uploaded = st.session_state["json_upload"]
    if uploaded is not None:
        try:
            st.session_state["json_text"] = uploaded.getvalue().decode("utf-8")
            st.session_state["json_provenance"] = (
                f"Uploaded JSON file: {uploaded.name} (manual paste, unverified)"
            )
        except UnicodeDecodeError:
            pass  # Not UTF-8; validation of the pasted text will report it.


left, right = st.columns(2)

with left:
    st.subheader("Source invoice")
    uploaded = st.file_uploader(
        "Upload source invoice (optional preview)",
        type=["png", "jpg", "jpeg", "pdf"],
        key="source_upload",
    )
    render_uploaded_invoice(uploaded)
    # Identity of the current source upload; changing it invalidates any
    # previous validation result so stale output never survives a swap.
    st.session_state["source_id"] = (
        f"{uploaded.name}:{uploaded.size}" if uploaded is not None else ""
    )

with right:
    st.subheader("Extracted JSON")

    fixture_choice = st.selectbox(
        "Load a bundled demo fixture (offline sample, not a live extraction)",
        options=["— none —"] + FIXTURE_NAMES,
        key="fixture_choice",
        on_change=_on_fixture_change,
    )

    st.file_uploader(
        "Or upload a JSON file (optional)",
        type=["json"],
        key="json_upload",
        on_change=_on_json_upload,
    )

    st.text_area(
        "Paste the Playground JSON response here",
        height=300,
        key="json_text",
    )

    validate_clicked = st.button("Validate invoice", type="primary", key="validate_button")

    # Validate only on explicit click; results are tied to the exact text that
    # was validated so stale results never show for a new invoice.
    if validate_clicked:
        text = st.session_state.get("json_text", "")
        source_id = st.session_state.get("source_id", "")
        provenance = st.session_state.get(
            "json_provenance", "Manually pasted JSON (unverified)"
        )
        if not text.strip():
            st.session_state["result"] = {
                "text": text,
                "source_id": source_id,
                "provenance": provenance,
                "status": "INVALID_JSON_OR_SCHEMA",
                "error": "Paste a JSON object first.",
                "flags": [],
                "draft": None,
            }
        else:
            try:
                invoice = parse_invoice(text)
                flags = review_flags(invoice)
                st.session_state["result"] = {
                    "text": text,
                    "source_id": source_id,
                    "provenance": provenance,
                    "status": review_status(flags),
                    "error": None,
                    "flags": flags,
                    "draft": draft_json(invoice),
                }
            except ValueError as exc:
                st.session_state["result"] = {
                    "text": text,
                    "source_id": source_id,
                    "provenance": provenance,
                    "status": "INVALID_JSON_OR_SCHEMA",
                    "error": str(exc),
                    "flags": [],
                    "draft": None,
                }

    result = st.session_state.get("result")
    if (
        result
        and result["text"] == st.session_state.get("json_text", "")
        and result["source_id"] == st.session_state.get("source_id", "")
    ):
        if result["status"] == "CHECKS_PASSED":
            st.success("CHECKS_PASSED")
        elif result["status"] == "NEEDS_REVIEW":
            st.warning("NEEDS_REVIEW")
        else:
            st.error("INVALID_JSON_OR_SCHEMA")

        st.caption(f"Source: {result['provenance']}")
        if result["error"]:
            st.code(result["error"], language=None)
        if result["flags"]:
            for flag in result["flags"]:
                st.write(f"- {flag}")
        if result["draft"] is not None:
            st.json(json.loads(result["draft"]))
            st.download_button(
                "Download draft JSON",
                data=result["draft"],
                file_name="invoice_draft.json",
                mime="application/json",
            )

st.divider()
st.caption(DISCLAIMER)
