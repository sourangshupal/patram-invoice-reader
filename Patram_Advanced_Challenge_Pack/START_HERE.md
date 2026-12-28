# Patram advanced demo pack
Eleven fictional test documents: eight upgraded scenarios from the earlier pack plus three new dense two-page bills. No real customer data, legally valid tax IDs, bank details or signatures. Handwritten-style and degraded scans are simulations, not genuine handwriting or scanner captures. GST values are illustrative, not tax advice.

## Files
| Document | Challenge | Playground |
|---|---|---|
| 01_dense_gst_invoice.png | 16 rows, several GST rates, dense fields | Chat / Extract |
| 02_multipage_corporate_invoice.pdf | 26 rows over two pages; repeated headers; final-page totals | Chat / Parse |
| 03_hindi_english_invoice.png | Code-mixed descriptions | Chat / Parse |
| 04_handwritten_style_invoice.png | Simulated handwritten form and PAID stamp | Chat |
| 05_degraded_scan_invoice.png | Tilt, fold, scan noise and faint text | Chat |
| 06_mixed_document_bundle.pdf | Purchase order, invoice, delivery note | Classify / Split / Chat |
| 07_discount_roundoff_mismatch.png | Discounts, freight, round-off and intentional INR 75 printed error | Chat |
| 08_obscured_invoice_missing_po.png | Masked identifier, blank PO, no payment status | Chat |
| 09_electricity_utility_bill.pdf | Dense utility bill: consumer fields, meter, tariffs, 12 months history, 30 daily readings, QR demo, conditional amounts | Chat / Extract / Parse |
| 10_hospital_itemized_statement.pdf | 28 itemized charges across departments, insurer approval, deposits, reconciliation | Chat / Parse |
| 11_telecom_usage_bill.pdf | Four services, 16 chargeable events, billing history, adjustments and GST | Chat / Parse |
| 09_electricity_utility_bill.pdf | Dense utility bill: consumer fields, meter, tariffs, 12 months history, 30 daily readings, QR demo, conditional amounts | Chat / Extract / Parse |
| 10_hospital_itemized_statement.pdf | 28 itemized charges across departments, insurer approval, deposits, reconciliation | Chat / Parse |
| 11_telecom_usage_bill.pdf | Four services, 16 chargeable events, billing history, adjustments and GST | Chat / Parse |

Upload only files under documents/. Use the matching prompt in prompts/ in a fresh Chat session. The PDFs also have individual PNG page renders under page_images/ for environments that only accept image input; keep page order. The split/classify UI may use different controls; use Chat with the supplied packet prompt for comparable structured answers. The follow-up file contains question/answer pairs; read the question only to the model. Ground-truth JSONs are authored from the source values, not Patram responses.

For the degraded scan, ground truth assumes all printed values remain readable; a justified abstention may be appropriate in a live test. For the obscured number, the correct answer is null; it was never rendered. For Case 07, compare extraction and deterministic arithmetic independently.

These schemas are intentionally richer than the original simple invoice validator. Use Cases 01–11 for Playground demos; retain the original three simple cases for Sections 7–8 unless the validator is explicitly extended to support discounts, tax-inclusive line totals, freight, round-off and multi-page/mixed-document schema. Rehearse in Playground before recording, and report actual outputs rather than presenting source answer keys as model results.

The new bills use document-specific schemas. All original invoice variants have additional rows and/or operational metadata; use the matching new answer keys, not old ones. Case 09 has a non-payment demonstration QR containing only demo text. It is inspired by the density of the reference electricity bill but does not reproduce any real account or supplier.

The new bills use document-specific schemas. All original invoice variants have additional rows and/or operational metadata; use the matching new answer keys, not old ones. Case 09 has a non-payment demonstration QR containing only demo text. It is inspired by the density of the reference electricity bill but does not reproduce any real account or supplier.
