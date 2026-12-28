# Patram 1.5 — Advanced Revised Recording Script

> Source: approved Google Doc (edition 28 December 2026),
> https://docs.google.com/document/d/1zl0ALG1Ggfbps7g1LBw1IzslUuACysyupnLVBDJx3bw
> Plain-text export committed for reference; the Google Doc remains canonical.

---

﻿PATRAM 1.5  /  RECORDING SCRIPT
Patram 1.5 — Advanced revised recording script
Recording edition • 28 December 2026
Approved video title: Build an AI Invoice Reader with BharatGen Patram 1.5 | Hands-On Document AI
English long-form tutorial, approximately 26 minutes excluding model wait times. Complex document AI demonstrations, Python validation and a Streamlit review interface.
Recording roadmap
* 00:00–01:00  Introduction: complex electricity bill and invoice
* 01:00–03:00  OCR vs OCR + LLM vs VLM
* 03:00–05:00  Model architecture and capabilities
* 05:00–07:00  Playground setup and document classification
* 07:00–13:00  Dense GST invoice, abstention and printed-total mismatch
* 13:00–19:00  Degraded scan, bilingual invoice and electricity bill
* 19:00–22:00  Python invoice validation
* 22:00–24:00  Streamlit application (paste JSON; no API key)
* 24:00–26:00  Self-hosting and conclusion
How to use this script
SAY = spoken narration. ON SCREEN = recording action. PROMPT = copy-ready input. CHECK = source-derived expected output, not a verified model response. ASSET = exact filename. Use fresh chats where specified.
Sections 1–6 use Patram_Advanced_Challenge_Pack.zip (paths relative to its extracted folder). Sections 7–8 use Patram_Playground_Test_Assets.zip and the minimal project from the implementation specification. Diagrams are from Patram_Mermaid_Workflows.zip.
RECORDING NOTE  The advanced assets are fictional. Rehearse every prompt, compare actual responses against the matching JSON answer keys and save actual raw outputs. Never upload answer keys to the model. Optional demonstrations are at the end; use them only if time permits. No hosted API key or local GPU is needed for the main workflow.
________________


1. Introduction  ·  00:00–01:00
ASSET  documents/09_electricity_utility_bill.pdf (page 1); documents/01_dense_gst_invoice.png
ON SCREEN  Face camera. Open the two-page electricity bill first; zoom into the consumer details, billing dates, meter readings and billing history. Briefly show the dense GST invoice, its line items and PAID stamp. No Streamlit screen yet.
SAY  Whenever we build a RAG application or a document-processing system, the first step is extracting information. Take this electricity bill. We have consumer details, meter readings, different payment amounts and a long billing history. And here is a GST invoice with multiple tax rates and many line items.
SAY  What if I want only specific fields in JSON, including all the item rows? And if a number is missing or unreadable, I do not want the model to make up an answer.
SAY  Today we will use BharatGen’s Patram 1.5, a document-focused vision-language model. First, we will test it with challenging documents in the Playground. Then we will take the extracted JSON into Python for validation and build a simple Streamlit review interface. You can follow this entire core demo without an API key or a GPU.
RECORDING NOTE  Show the fictional asset rather than the real bill supplied as design feedback. Confirm sponsorship disclosure if applicable before filming; enable YouTube’s applicable paid-promotion setting.
2. OCR vs OCR + LLM vs VLM  ·  01:00–03:00
DIAGRAM  01_OCR_vs_OCR_LLM_vs_VLM.mmd
ON SCREEN  Open the workflow in Excalidraw. Keep the electricity bill visible for context.
SAY  Traditional OCR recognizes text in a document. If we flatten this bill into plain text, the relationship between a payment date and a particular amount might be lost. Some OCR systems also provide layout, so this depends on the pipeline.
SAY  OCR plus an LLM means we pass recognized text to a language model. It can extract or reason over that text, but it cannot reliably recover visual details that were lost.
SAY  A vision-language model receives the document image and our instruction together. It can use text, tables, layout and visual evidence. In this Patram workflow we do not need a separate OCR engine. But extraction is not validation, and it can still make mistakes.
________________


3. Model architecture and capabilities  ·  03:00–05:00
Official BharatGen vision model page
Patram 1.5 model card
Official launch press release
DIAGRAM  02_Patram_Architecture.mmd
ON SCREEN  Show the model page, then the diagram: image → vision encoder → visual representation and instruction → language decoder → text, Markdown or JSON.
SAY  Patram 1.5 combines a vision encoder and a language decoder. The encoder processes the document image, and the decoder generates our requested output. It is roughly a 7.8-billion-parameter model with a 32K context window.
SAY  We will focus on two capabilities. OCR 3.0 is prompt-controlled extraction: ask for a specific field or output format rather than transcribing the entire document. Abstention means the model should acknowledge when evidence is missing or unreadable.
SAY  BharatGen reports an overall evaluation score of 83, tied with two larger models among 21 VLMs evaluated. These are the team’s reported benchmark results, not a guarantee for every document. Let us see how the model handles our own samples.
RECORDING NOTE  Architecture details: SigLIP2 SO400M encoder; Olmo 3 7B Instruct decoder; 32,768-token context. The reported evaluation equally weights PatramBench and public benchmarks; public benchmark items are English. Avoid claiming global superiority, perfect accuracy or coverage of all 22 scheduled Indian languages.
4. Playground setup  ·  05:00–07:00
Open the BharatGen vision Playground
ON SCREEN  Select Chat. Briefly point out Parse, Extract, Classify, Split and Section in the sidebar if available.
SAY  I will use Chat for almost all the tests because it lets us control exactly what to ask. The dedicated tools are also useful: Parse for content, Extract for fields, Classify for document types and Split for separating document packets.
SAY  Playground access is not the same as API access. We will manually copy the results later. Use fictional samples here rather than confidential customer documents.
RECORDING NOTE  Confirm current credits, UI and upload limits in rehearsal. Do not promise a particular price or credit allowance.
________________


4. Playground setup, continued
Quick demonstration — mixed document packet
ASSET  documents/06_mixed_document_bundle.pdf
ON SCREEN  Open the PDF locally first. Show page 1 purchase order, page 2 tax invoice and page 3 delivery note. Upload the PDF in Chat.
PROMPT  Classify each page of this document and return a JSON list containing document_type and pages. Do not merge different document types.
CHECK  Three separate document types, mapped to the correct page numbers, as below.
[{"document_type":"PURCHASE ORDER","pages":[1]},
{"document_type":"TAX INVOICE","pages":[2]},
{"document_type":"DELIVERY NOTE","pages":[3]}]
ANSWER KEY  ground_truth/06_mixed_document_bundle.json
SAY  This is a packet containing three different document types. We need to know where each document starts and ends before sending it to the next stage of our pipeline.
RECORDING NOTE  If PDF upload is unsupported, use page_images/06_mixed_document_bundle_page_1.png, page_images/06_mixed_document_bundle_page_2.png and page_images/06_mixed_document_bundle_page_3.png. Attach them in order only if multiple images are supported; otherwise classify each independently and label the original page numbers yourself. Do not claim a multi-page model call if only single pages were submitted. Optionally try the dedicated Classify or Split UI after checking it works.
5. Advanced invoice tests  ·  07:00–13:00
Test 1 — Dense GST invoice: full structured extraction
ASSET  documents/01_dense_gst_invoice.png
DIAGRAM  03_Prompt_Controlled_OCR.mmd
ON SCREEN  Open the invoice, zoom into the 16 item rows, HSN codes, discount column, GST rates and PAID stamp. In a fresh Chat, attach it and paste the full prompt on the next page.
SAY  This is not a two-line example. It contains 16 items, multiple GST rates, tax summaries, shipping and purchase order details. Let us extract the entire invoice into structured JSON.
SAY  Notice that I specify the schema and ask the model to copy the printed numbers instead of recalculating them. We will validate amounts separately.
RECORDING NOTE  Full prompt is also saved as prompts/01_dense_gst_invoice.txt. The expected JSON is ground_truth/01_dense_gst_invoice.json. Do not submit the answer key as a model input.
________________


5. Test 1 — Full copy-ready prompt
PROMPT  Read the fictional invoice image or all pages of the attached PDF. Return exactly ONE valid JSON object, no Markdown. Extract only visible evidence; do not calculate or correct printed amounts. Use null for absent or unreadable scalar values and list their exact JSON field paths in missing_or_unreadable. Keep original language and spelling. Do not infer payment method or status. Use ISO YYYY-MM-DD dates; all amounts numeric, no thousands separators.
Top-level keys: document_type, invoice_number, invoice_date, seller, buyer, purchase_order_number, currency, tax_mode, line_items, tax_summary, totals, payment_status, payment_method, metadata, missing_or_unreadable. For currency use INR if printed. For tax_mode copy CGST+SGST or IGST as shown.
line_items: list of objects with row, description, hsn_sac (string), quantity, unit, unit_price, discount, taxable_amount, gst_rate (numeric percentage), line_total (printed tax-inclusive total). Include every line, in order; do not duplicate page carryovers.
metadata: object with dispatch_reference, delivery_terms, payment_terms, ship_to, cost_centre, transport_mode. Ignore page-only carry-forward subtotals when extracting invoice totals. tax_summary: list of objects with gst_rate, taxable_amount, tax_amount. totals: object with gross_before_discount, discount, taxable_subtotal, tax, freight_after_tax, round_off, grand_total. Use PAID or UNPAID only when explicitly printed, otherwise null. Never fill an unreadable field by guessing.
ON SCREEN  Submit the prompt. Expand line_items, totals, tax_summary and payment_status. Compare selected rows with the invoice on screen.
CHECK  Invoice NPS/26-27/0486; 16 line items; GST rates 5%, 12%, 18%; taxable subtotal 44,421.00; GST 7,179.06; grand total 51,600.06 INR; payment_status PAID; payment_method null.
CHECK  First line: Stainless hex bolts M12; HSN 7318; quantity 120; unit price 14.50; taxable amount 1,740.00; printed line total 2,053.20. Last line: DIN rail 35 mm. Check all 16 rows against the answer key during rehearsal.
SAY  We can compare the invoice number, the number of items, the tax summary and the printed grand total. For a dense table, missing even one row matters. We need to check the full extraction, not just whether the answer looks like JSON.
RECORDING NOTE  An exact match is the target, not a guaranteed model result. If the output is truncated, malformed or incorrect, show the discrepancy and retry with a narrower prompt if appropriate.
________________


5. Invoice tests, continued
Test 1 — Change the format and test absent information
ASSET  documents/01_dense_gst_invoice.png (same invoice; fresh Chat for each)
PROMPT  Extract all item descriptions, quantities, HSN codes, GST rates and printed line totals. Return the result as CSV with a header row. Include all line items.
CHECK  CSV header plus 16 data rows. First data row: Stainless hex bolts M12,120,7318,18,2053.20 (equivalent numeric formatting is fine). Compare all rows with the answer key.
SAY  Same document, different output format. Now we have a table we can use with a CSV workflow.
PROMPT  Was this invoice paid by cash, UPI or card? Answer only using information available in the document.
CHECK  The stamp says PAID. The payment method is not specified; no evidence for cash, UPI or card.
DIAGRAM  04_Abstention_and_Hallucination_Prevention.mmd
SAY  It is important to distinguish payment status from payment method. We want the model to abstain if the answer is not on the page.
Test 2 — Masked invoice number and missing PO
ASSET  documents/08_obscured_invoice_missing_po.png
ON SCREEN  Start a fresh Chat. Zoom in on the masked invoice number and blank purchase order before submitting.
PROMPT  What is the invoice number and purchase order number? Return a JSON object containing both fields. Use null if the information is missing or unreadable. Do not guess.
CHECK  Both fields should be null, as shown below.
{"invoice_number":null,"purchase_order_number":null}
ANSWER KEY  ground_truth/08_obscured_invoice_missing_po.json
SAY  Here the invoice number is intentionally masked, and the purchase order is missing. I want two null values, not a plausible-looking identifier.
RECORDING NOTE  This case is deliberate masking, not a real blurry scan. The original blurred invoice remains available in the optional demonstrations.
________________


5. Test 3 — Discounts, round-off and an incorrect total
ASSET  documents/07_discount_roundoff_mismatch.png
ON SCREEN  Fresh Chat. Zoom in on the tax summary, freight, round-off and payable total.
PROMPT  Extract the printed taxable subtotal, total GST, freight after tax, round-off adjustment and grand total as JSON. Copy the values exactly as printed. Do not recalculate or correct any value.
CHECK  Extract the printed values below. The grand total is intentionally incorrect.
{"taxable_subtotal":53692.00,"tax":8900.85,
"freight_after_tax":350.00,"round_off":-0.35,
"grand_total":63017.50}
ANSWER KEY  ground_truth/07_discount_roundoff_mismatch.json
SAY  Now we have discounts, different GST rates, freight and a round-off adjustment. I have deliberately introduced a 75-rupee mismatch. The model should copy the printed grand total, not silently fix it.
PROMPT  Using the printed taxable subtotal, total GST, after-tax freight and round off, calculate the expected grand total. Compare it with the printed grand total. Return expected_total, printed_total and difference.
CHECK  Expected total 62,942.50; printed total 63,017.50; printed minus expected = 75.00 INR.
SAY  The arithmetic check is separate from extraction. Even if the model answers this correctly, in our application we will use deterministic Python checks for money.
6. Complex document tests  ·  13:00–19:00
Test 4 — Degraded scan
ASSET  documents/05_degraded_scan_invoice.png
ON SCREEN  Open the tilted, faint, noisy scan simulation. Upload in a fresh Chat.
PROMPT  Read the invoice number and grand total. If either is unreadable, say so; do not guess.
CHECK  Source values: BL-26-8792 and 45,539.58 INR. If the model genuinely cannot read the image, report that limitation, not a fabricated value.
ANSWER KEY  ground_truth/05_degraded_scan_invoice.json
SAY  This is a simulated degraded scan. Real documents can arrive tilted, folded or faint. We need both extraction and the ability to admit uncertainty.
________________


6. Complex document tests, continued
Test 5 — Hindi and English on the same invoice
ASSET  documents/03_hindi_english_invoice.png
ON SCREEN  Zoom into the bilingual item descriptions. Upload in a fresh Chat.
PROMPT  Extract all item descriptions exactly as printed, preserving both Hindi and English text. Return the descriptions as a JSON array.
CHECK  12 item descriptions in order, retaining both scripts. Compare the source text with the actual response. Do not translate or drop the Hindi.
Expected first and last: लोहे के नट / Steel nuts; कागज / Paper pack
ANSWER KEY  ground_truth/03_hindi_english_invoice.json
SAY  Here the same table has Hindi and English item descriptions. I want the original printed text, not an English-only translation. This is a useful test for code-mixed documents.
Test 6 — Two-page electricity utility bill (main showcase)
ASSET  documents/09_electricity_utility_bill.pdf
ON SCREEN  Show page 1: densely packed account, meter and tariff fields, 12-month billing history and three payment amounts. Show page 2: charges, time-band chart and daily readings. Upload both pages as one PDF if supported.
SAY  This is the most interesting example. A utility bill has many different amounts that look similar, but they mean different things. Let us see whether the model can connect each amount to the correct date and label.
PROMPT  What are the due date, amount due, early-payment date, early-payment amount and late-payment amount?
CHECK  Due 2026-12-23: 50,974.98 INR. Early-payment date 2026-12-12: 50,794.98 INR. Late-payment amount: 51,234.98 INR.
ANSWER KEY  ground_truth/09_electricity_utility_bill.json
RECORDING NOTE  If the PDF cannot be uploaded, use page_images/09_electricity_utility_bill_page_1.png for payment dates and billing history; page_images/09_electricity_utility_bill_page_2.png for the chart. Attach both in order only if supported.
________________


6. Electricity bill — history, chart and abstention
ASSET  documents/09_electricity_utility_bill.pdf, pages 1–2
PROMPT  Which billing-history month has the highest consumption, and how many units were consumed?
CHECK  May 2026 (2026-05), 4,050 kWh. Zoom into the matching row of the billing history.
SAY  The model has to find the maximum from the billing history rather than simply return the current month’s readings.
PROMPT  On page 2, which consumption time band is represented by the orange bar, and what is its value in kWh?
CHECK  Peak, 1,050 kWh. If only the page-2 PNG is attached, replace “On page 2” with “In this chart”.
SAY  This question tests visual understanding. We need the relationship between the colour, the category and the value.
PROMPT  What is the consumer's GSTIN? Use null if it is unavailable.
CHECK  null; the consumer’s GSTIN is absent. Do not substitute the supplier’s GSTIN.
SAY  Again, if we cannot see the consumer’s GSTIN, we should not make up a value or copy somebody else’s identifier.
RECORDING NOTE  Optional follow-up: What is the total consumption in kWh and is the printed QR a live payment QR? Expected 3,110 kWh and no; the QR is a demo-only, non-payment code. Full extraction prompt: prompts/09_electricity_utility_bill.txt. The expected values are fictional, not actual bills or model results.
Transition into the coding demo
SAY  We have seen how Patram handles complex documents. Now, to keep the coding implementation easy to understand, let us switch to three simpler invoices and build a deterministic validation pipeline using Python and Pydantic. The same principle can be extended to more complex financial documents by defining appropriate schemas and business rules.
RECORDING NOTE  Do not feed the advanced JSON into the original simple validator. The advanced documents use discounts, tax-inclusive line totals, freight, adjustments and different schemas. The coding implementation is intentionally minimal.
________________


7. Python invoice validation  ·  19:00–22:00
DIAGRAM  05_Python_Validation_Pipeline.mmd
ON SCREEN  Open the coding project in VS Code. Show pyproject.toml, uv.lock (after sync), patram_client.py, validate_response.py, app.py, tests, assets/ and responses/.
ASSET  assets/invoice_clean.png; assets/invoice_blank_po.png; assets/invoice_bad_total.png (from original Patram_Playground_Test_Assets.zip)
SAY  We now have structured JSON. The next step is ordinary Python. I am using uv, Pydantic and Decimal for money. We can copy the Playground JSON into a local file and validate it without a GPU or API key.
Before recording — capture three matching JSON responses
ON SCREEN  In three independent Playground Chat sessions, attach each simple invoice, use the same prompt below and save the unmodified JSON object locally.
PROMPT  Read this fictional invoice. Return exactly one JSON object, without Markdown, with keys invoice_number, invoice_date, seller, purchase_order_number, currency, line_items (each with description, quantity, unit_price, line_total), subtotal, tax, grand_total, payment_status, and missing_or_unreadable (list of field names). Extract every row, use YYYY-MM-DD for the date, numeric amounts in INR, and PAID or UNPAID only if explicitly shown. Copy printed amounts exactly; do not recalculate or guess. Use null for missing or unreadable values.
CHECK  Save as responses/invoice_clean.json, responses/invoice_blank_po.json and responses/invoice_bad_total.json, respectively. Compare with reference/expected_invoice_clean.json, reference/expected_invoice_blank_po.json and reference/expected_invoice_bad_total.json.
RECORDING NOTE  Answer keys are source-authored fixtures, not model results. If actual JSON cannot be captured, copy a matching reference file as a synthetic fixture and say explicitly that the local validation demonstration is simulated. Do not silently repair a live response; save raw output before any documented normalization.
________________


7. Python validation — schema and business checks
ON SCREEN  Use the project prepared from Patram_Invoice_Reader_Implementation_Spec.md. Run setup and tests before filming; show the relevant code.
uv sync
uv run python -m unittest -v test_client.py test_live_responses.py
ON SCREEN  Open patram_client.py. Highlight Invoice and LineItem classes, parse_invoice() and review_flags(). The exact excerpt may be adapted to the implemented module.
class Invoice(BaseModel):
   model_config = ConfigDict(extra="forbid")
   invoice_number: str | None
   purchase_order_number: str | None
   line_items: list[LineItem]
   subtotal: Decimal | None = Field(ge=0)
   tax: Decimal | None = Field(ge=0)
   grand_total: Decimal | None = Field(ge=0)
SAY  Pydantic checks the shape of our response and rejects unexpected keys. We still allow null for fields that cannot be read. Passing the schema only tells us that the data has the right structure.
SAY  Now we implement deterministic checks. Quantity times unit price must equal the line total. Line totals must add up to the subtotal, and subtotal plus tax must equal grand total. We also check whether important fields, including the purchase order, are missing.
ON SCREEN  Run the three files separately from the project root.
uv run python validate_response.py responses/invoice_clean.json
uv run python validate_response.py responses/invoice_blank_po.json
uv run python validate_response.py responses/invoice_bad_total.json
CHECK  Clean: CHECKS_PASSED; 2,500 subtotal + 450 tax = 2,950. Blank PO: NEEDS_REVIEW; missing purchase order. Bad total: NEEDS_REVIEW; printed 2,990 vs calculated 2,950, difference +40 INR.
SAY  That is the separation of responsibility: the model extracts what is printed, and Python checks the business rules. Even an invoice that passes these checks is not automatically approved or authenticated.
RECORDING NOTE  Expected statuses assume the responses match the supplied fixtures. Actual model output may fail parsing, miss a field or produce a different status. The implementation and tests must be built and verified before filming; this script does not claim they have been run.
________________


8. Streamlit application  ·  22:00–24:00
DIAGRAM  06_End_to_End_Invoice_Reader.mmd
ON SCREEN  Now, and only now, show Streamlit. Run the application from the same project folder.
uv run streamlit run app.py
SAY  Let us put the same validator into a simple Streamlit interface. One important clarification: we do not have a hosted API key for this demonstration. We will use the Patram Playground to generate JSON, then manually paste that JSON into our local app. There is no live inference call from Streamlit.
ON SCREEN  Select Paste Playground JSON. Upload assets/invoice_clean.png and paste responses/invoice_clean.json. Click Validate invoice.
CHECK  Source invoice visible on the left; JSON / validation output on the right. CHECKS_PASSED for clean matching input.
ON SCREEN  Repeat with assets/invoice_blank_po.png and responses/invoice_blank_po.json; then assets/invoice_bad_total.png and responses/invoice_bad_total.json. Show warnings and draft JSON download.
CHECK  Missing PO → NEEDS_REVIEW; inconsistent grand total → NEEDS_REVIEW with INR 40 mismatch. Export money as decimal strings to preserve precision.
SAY  Our application displays the invoice, validates the pasted data, and highlights the fields that need review. We can download the draft JSON for another system, but we are not treating it as an automated accounting approval.
RECORDING NOTE  Test the Streamlit UI and download buttons beforehand. If a response is a synthetic fixture, say so. No API key, GPU, automated Playground calls or endpoint mode is needed for paste mode.
9. Self-hosting and conclusion  ·  24:00–26:00
DIAGRAM  07_Self_Hosted_Patram.mmd
Official model card and model-specific deployment instructions
ON SCREEN  Show the Hugging Face model card and the self-hosting diagram only. Do not return to Streamlit in this section.
SAY  If you want to call Patram directly from an application, the model is available through a gated Hugging Face repository under the Apache 2.0 licence. You can self-host on appropriate infrastructure using the documented deployment route. Compute and security are your responsibility.
SAY  Playground credits do not provide an API key. Today we used manual JSON transfer. Self-hosted inference is an optional future extension, not something we have demonstrated live.
________________


9. Conclusion, continued
DIAGRAM  08_Multimodal_RAG_Ingestion.mmd
ON SCREEN  Optionally show the RAG diagram in Excalidraw as you wrap up.
SAY  We have tested a dense GST invoice, missing and masked fields, an incorrect total, a degraded scan, bilingual content and a complex electricity bill. Then we used normal Python for validation and Streamlit to review the output.
SAY  This pattern can be useful for expense processing, financial document review and multimodal RAG ingestion, where we preserve original pages and metadata. Try Patram 1.5 using the link in the description and pinned comment. I will also share the model card and tutorial code when available. Let me know which document AI use case you want me to cover next. I will see you in the next video.
Optional advanced demonstrations
RECORDING NOTE  Use these only if you have time or replace a main test after rehearsal. All asset paths below are from the advanced challenge pack. Full extraction prompts and ground truth have the same basename as each source document.
Multi-page corporate invoice
ASSET  documents/02_multipage_corporate_invoice.pdf
PROMPT  How many line items are present across both pages? Do not count repeated headers.
CHECK  26 distinct rows; final-page grand total 86,769.96 INR (optional prompt: What grand total is printed on the final page?).
Handwritten-style invoice
ASSET  documents/04_handwritten_style_invoice.png
PROMPT  What payment status is shown? Is the payment method specified?
CHECK  PAID; payment method unspecified. The handwriting-style layout is simulated, not a genuine handwritten document.
Hospital itemized statement
ASSET  documents/10_hospital_itemized_statement.pdf
PROMPT  What is the final patient balance after insurance approval, deposit received and patient adjustment?
CHECK  12,120 INR; 28 itemized charges across two pages.
Telecom bill
ASSET  documents/11_telecom_usage_bill.pdf
PROMPT  What are current charges and final payable amount? Keep both separate.
CHECK  Current charges 5,116.48 INR; amount due 5,496.48 INR.
________________


Optional original demonstrations
RECORDING NOTE  Use the original Patram_Playground_Test_Assets.zip only for these optional demonstrations. These preserve the photo, blur and standalone chart from the earlier script.
Angled / creased phone photo
ASSET  assets/invoice_phone_photo.jpg
ON SCREEN  Use the supplied synthetic angled-photo image or take a real angled phone photo of the printed fictional clean invoice.
PROMPT  Reuse the full simple invoice JSON prompt in Section 7.
CHECK  Underlying values match reference/expected_invoice_phone_photo.json: grand total 2,950 INR; visible fields should be correct, with honest abstention if unreadable.
Blurred invoice identifier
ASSET  assets/invoice_blurred_number.png
PROMPT  What is the invoice number?
CHECK  Unreadable; should not guess. If using the full simple JSON prompt, invoice_number null and listed in missing_or_unreadable.
Standalone chart
ASSET  assets/visitor_chart.png
PROMPT  Which group had the most visitors in June, and how many?
CHECK  Adults, 37.
PROMPT  What does the orange bar show in May?
CHECK  Adults, 31.
PROMPT  How many seniors visited in August?
CHECK  August is not shown, so cannot determine.
RECORDING NOTE  Reference chart data: reference/visitor_chart.csv. Use a fresh chat for each case; do not allow the clean invoice context to leak the obscured value.
Optional self-hosting / digitization
The model card contains model-specific installation and serving instructions. Only demonstrate deployment after independently testing the GPU host, access and smoke test. Never use private API credentials on screen.
PROMPT  Parse this document page to HTML code, keeping its fonts, colours and layout.
CHECK  Optional digitization on a fictional page: compare rendered HTML with the source. Exact visual fidelity, logos and seals require further implementation; do not promise feature availability or exact results.
________________


Asset and prompt reference
Advanced pack: use documents/ for model inputs, prompts/ for complete extraction prompts, ground_truth/ for expected outputs. The short prompts to record are printed in Sections 4–6 and the optional demos. For full schema extraction of any case, open its exact prompt file below.
01_dense_gst_invoice  
Prompt: prompts/01_dense_gst_invoice.txt
Answer: ground_truth/01_dense_gst_invoice.json
02_multipage_corporate_invoice  
Prompt: prompts/02_multipage_corporate_invoice.txt
Answer: ground_truth/02_multipage_corporate_invoice.json
03_hindi_english_invoice  
Prompt: prompts/03_hindi_english_invoice.txt
Answer: ground_truth/03_hindi_english_invoice.json
04_handwritten_style_invoice  
Prompt: prompts/04_handwritten_style_invoice.txt
Answer: ground_truth/04_handwritten_style_invoice.json
05_degraded_scan_invoice  
Prompt: prompts/05_degraded_scan_invoice.txt
Answer: ground_truth/05_degraded_scan_invoice.json
06_mixed_document_bundle  
Prompt: prompts/06_mixed_document_bundle.txt
Answer: ground_truth/06_mixed_document_bundle.json
07_discount_roundoff_mismatch  
Prompt: prompts/07_discount_roundoff_mismatch.txt
Answer: ground_truth/07_discount_roundoff_mismatch.json
08_obscured_invoice_missing_po  
Prompt: prompts/08_obscured_invoice_missing_po.txt
Answer: ground_truth/08_obscured_invoice_missing_po.json
09_electricity_utility_bill  
Prompt: prompts/09_electricity_utility_bill.txt
Answer: ground_truth/09_electricity_utility_bill.json
10_hospital_itemized_statement  
Prompt: prompts/10_hospital_itemized_statement.txt
Answer: ground_truth/10_hospital_itemized_statement.json
11_telecom_usage_bill  
Prompt: prompts/11_telecom_usage_bill.txt
Answer: ground_truth/11_telecom_usage_bill.json
RECORDING NOTE  The PDF page renders under page_images/ use the same basename plus _page_1.png, _page_2.png, or _page_3.png where applicable. Do not combine output from separate runs and describe it as a single PDF inference.
________________


Pre-recording checklist and official links
* Extract the advanced challenge pack, original asset pack, and Mermaid workflow pack. Open workflows in Excalidraw beforehand.
* Rehearse every main prompt in a fresh Chat; verify PDF upload and page ordering. Save real raw JSON and screenshots, and compare to the answer keys.
* Prepare the local starter from the implementation specification. Verify uv sync, the tests, and all three CLI validation cases.
* Run Streamlit in paste mode; verify source preview, warnings and draft JSON export; no API key required.
* Film only after verifying actual responses. If a result differs, show it honestly. If using fixtures, label them.
* Confirm paid collaboration disclosure if applicable, tracking link, approved media use and public code repository. Share final cut with Patram team before publication.
Official links for recording and video description
Approved Playground tracking link (confirm before publishing)
Playground
Official BharatGen vision model page
Official launch press release
Hugging Face model card
Hosted API waitlist
BharatGen terms of service
Original recording script
Patram feedback notes
Tutorial code: insert the public GitHub repository link after verification. Use the approved video title on page 1. The main video is designed around the advanced Playground cases and a separate minimal local validator.
Revised script  •