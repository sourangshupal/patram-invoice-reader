"""Integrity tests for the advanced challenge pack and supplied assets.

The pack ships Playground-demo material for Sections 4-6 of the recording
script (documents, extraction prompts, ground-truth JSONs, PDF page renders).
These tests only check that the supplied material is complete, unmodified and
self-consistent; the advanced document schemas are deliberately NOT part of the
simple invoice validator. All data is fictional. Run from the project root:

    uv run python -m unittest -v test_pack.py
"""

from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent
PACK = ROOT / "Patram_Advanced_Challenge_Pack"
REFERENCE = ROOT / "reference"
FIXTURES = ROOT / "fixtures"
WORKFLOWS = ROOT / "workflows"
DOCS = ROOT / "docs"

DOCUMENTS = {
    "01_dense_gst_invoice": ".png",
    "02_multipage_corporate_invoice": ".pdf",
    "03_hindi_english_invoice": ".png",
    "04_handwritten_style_invoice": ".png",
    "05_degraded_scan_invoice": ".png",
    "06_mixed_document_bundle": ".pdf",
    "07_discount_roundoff_mismatch": ".png",
    "08_obscured_invoice_missing_po": ".png",
    "09_electricity_utility_bill": ".pdf",
    "10_hospital_itemized_statement": ".pdf",
    "11_telecom_usage_bill": ".pdf",
}


class PackIntegrityTests(unittest.TestCase):
    def test_manifest_checksums_verify(self) -> None:
        manifest = ROOT / "MANIFEST.sha256"
        self.assertTrue(manifest.is_file())
        entries = [
            line.split()
            for line in manifest.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertGreaterEqual(len(entries), 70)
        for expected_hash, rel_path in entries:
            with self.subTest(file=rel_path):
                # The manifest lists ZIP-root paths; docs from the handoff
                # root live under docs/ in this project.
                candidate = ROOT / rel_path
                if not candidate.is_file():
                    candidate = DOCS / Path(rel_path).name
                data = candidate.read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), expected_hash)

    def test_all_documents_present_with_expected_types(self) -> None:
        for basename, extension in DOCUMENTS.items():
            with self.subTest(document=basename):
                path = PACK / "documents" / f"{basename}{extension}"
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertGreater(path.stat().st_size, 0)

    def test_each_document_has_a_matching_extraction_prompt(self) -> None:
        for basename in DOCUMENTS:
            with self.subTest(document=basename):
                prompt = PACK / "prompts" / f"{basename}.txt"
                self.assertTrue(prompt.is_file(), f"missing {prompt}")
                self.assertGreater(len(prompt.read_text(encoding="utf-8").strip()), 50)

    def test_each_document_has_a_valid_ground_truth_json(self) -> None:
        for basename in DOCUMENTS:
            with self.subTest(document=basename):
                answer = PACK / "ground_truth" / f"{basename}.json"
                self.assertTrue(answer.is_file(), f"missing {answer}")
                data = json.loads(answer.read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)
                if basename == "06_mixed_document_bundle":
                    # Document-specific packet schema: per-document payloads.
                    self.assertIn("documents", data)
                else:
                    self.assertIn("missing_or_unreadable", data)

    def test_page_images_cover_every_pdf(self) -> None:
        for basename, extension in DOCUMENTS.items():
            if extension != ".pdf":
                continue
            with self.subTest(document=basename):
                pages = sorted((PACK / "page_images").glob(f"{basename}_page_*.png"))
                self.assertGreaterEqual(len(pages), 1, f"no page images for {basename}")
                for page in pages:
                    self.assertGreater(page.stat().st_size, 0)

    def test_no_orphan_pack_files(self) -> None:
        prompt_names = {p.stem for p in (PACK / "prompts").glob("*.txt")}
        answer_names = {p.stem for p in (PACK / "ground_truth").glob("*.json")}
        self.assertEqual(prompt_names, set(DOCUMENTS))
        self.assertEqual(answer_names, set(DOCUMENTS))

    def test_followup_files_exist_and_match_documents(self) -> None:
        followups_md = PACK / "FOLLOWUP_PROMPTS.md"
        followups_json = PACK / "Followup_Prompts_and_Answers.json"
        for path in (followups_md, followups_json, PACK / "START_HERE.md"):
            self.assertTrue(path.is_file(), f"missing {path}")
        qa = json.loads(followups_json.read_text(encoding="utf-8"))
        self.assertEqual(set(qa), set(DOCUMENTS))
        text = followups_md.read_text(encoding="utf-8")
        headings = set(re.findall(r"^## (\d{2}_.+)$", text, flags=re.MULTILINE))
        self.assertEqual(headings, set(DOCUMENTS))


class SimpleFixtureTests(unittest.TestCase):
    def test_four_synthetic_fixtures_present_and_valid(self) -> None:
        names = [
            "invoice_clean.json",
            "invoice_blank_po.json",
            "invoice_blank_po_canonical.json",
            "invoice_bad_total.json",
        ]
        for name in names:
            with self.subTest(fixture=name):
                path = FIXTURES / name
                self.assertTrue(path.is_file(), f"missing {path}")
                json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue((FIXTURES / "README.md").is_file())

    def test_responses_folder_is_genuine_captures_only(self) -> None:
        responses = ROOT / "responses"
        self.assertTrue((responses / "README.md").is_file())
        # No synthetic fixture may live in responses/; genuine captures, when
        # added by the user, use the three standard filenames.
        json_files = {p.name for p in responses.glob("*.json")}
        self.assertEqual(
            json_files,
            {"invoice_clean.json", "invoice_blank_po.json", "invoice_bad_total.json"}
            & json_files,
        )


class ReferenceFixtureTests(unittest.TestCase):
    def test_reference_answer_keys_present_and_parse(self) -> None:
        expected = [
            "expected_invoice_clean.json",
            "expected_invoice_blank_po.json",
            "expected_invoice_bad_total.json",
            "expected_invoice_blurred_number.json",
            "expected_invoice_phone_photo.json",
        ]
        for name in expected:
            with self.subTest(reference=name):
                path = REFERENCE / name
                self.assertTrue(path.is_file(), f"missing {path}")
                json.loads(path.read_text(encoding="utf-8"))
        chart = REFERENCE / "visitor_chart.csv"
        self.assertTrue(chart.is_file())
        self.assertIn("month", chart.read_text(encoding="utf-8").splitlines()[0].lower())


class WorkflowAndDocsTests(unittest.TestCase):
    WORKFLOW_NAMES = [
        "01_OCR_vs_OCR_LLM_vs_VLM.mmd",
        "02_Patram_Architecture.mmd",
        "03_Prompt_Controlled_OCR.mmd",
        "04_Abstention_and_Hallucination_Prevention.mmd",
        "05_Python_Validation_Pipeline.mmd",
        "06_End_to_End_Invoice_Reader.mmd",
        "07_Self_Hosted_Patram.mmd",
        "08_Multimodal_RAG_Ingestion.mmd",
    ]
    DIAGRAM_TYPES = ("flowchart", "graph", "sequenceDiagram", "classDiagram")

    def test_all_eight_mermaid_workflows_present_with_valid_syntax(self) -> None:
        for name in self.WORKFLOW_NAMES:
            with self.subTest(workflow=name):
                path = WORKFLOWS / name
                self.assertTrue(path.is_file(), f"missing {path}")
                text = path.read_text(encoding="utf-8").strip()
                first_line = next(
                    ln.strip() for ln in text.splitlines() if ln.strip()
                )
                self.assertTrue(
                    first_line.startswith(self.DIAGRAM_TYPES),
                    f"unexpected Mermaid start: {first_line!r}",
                )

    def test_docs_contain_latest_script_and_spec(self) -> None:
        script = DOCS / "Patram_1.5_Advanced_Revised_Recording_Script.docx"
        spec = DOCS / "Patram_Advanced_Invoice_Reader_Implementation_Spec.md"
        self.assertTrue(spec.is_file(), f"missing {spec}")
        self.assertGreater(spec.stat().st_size, 1000)
        self.assertIn(
            "Advanced Invoice Reader", spec.read_text(encoding="utf-8")
        )
        # The recording script DOCX is internal-only (contains tracking and
        # production links); it is kept locally and not shipped in the public
        # repository, so its absence must not fail the suite.
        if not script.is_file():
            self.skipTest("recording script DOCX kept locally, not in public repo")
        self.assertGreater(script.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
