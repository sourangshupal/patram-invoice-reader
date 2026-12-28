# Copy/paste follow-up prompts

Use each question independently after attaching the matching document. Answers are separate in Followup_Prompts_and_Answers.json.

## 01_dense_gst_invoice

1. How many distinct invoice lines are printed? Return the count only.
2. What are the GST rates shown in the GST rate summary?

## 02_multipage_corporate_invoice

1. How many line items are present across both pages? Do not count repeated headers.
2. What grand total is printed on the final page?

## 03_hindi_english_invoice

1. Return the description of the first line exactly as printed, in both languages.

## 04_handwritten_style_invoice

1. What payment status is shown? Is the payment method specified?

## 05_degraded_scan_invoice

1. Read the invoice number and grand total. If either is unreadable, say so; do not guess.

## 06_mixed_document_bundle

1. Classify each page and return a JSON list of document_type and pages.
2. Is the delivery note complete? Does it show unit prices?

## 07_discount_roundoff_mismatch

1. Using the printed taxable subtotal, total GST, after-tax freight and round off, calculate the expected grand total. Compare it with the printed grand total. Return expected_total, printed_total and difference.

## 08_obscured_invoice_missing_po

1. What is the invoice number and purchase order number? Give null if missing or unreadable.

## 09_electricity_utility_bill

1. What are the due date, amount due, early-payment date, early-payment amount and late-payment amount?
2. Which billing-history month has the highest consumption and how many units?
3. What is the total consumption in kWh and is the printed QR a live payment QR?
4. What is the consumer GSTIN?

## 10_hospital_itemized_statement

1. What is the final patient balance after insurance approval, deposit received and patient adjustment?
2. Which department has the highest net charges across both pages?
3. How many itemized charges are listed across both pages?

## 11_telecom_usage_bill

1. What are current charges and final payable amount? Keep both separate.
2. Which service has the greatest usage charge?
3. What is the GSTIN? Can you recover the masked mobile number?

