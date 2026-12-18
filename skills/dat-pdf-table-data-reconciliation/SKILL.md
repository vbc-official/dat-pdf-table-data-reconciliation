---
name: dat-pdf-table-data-reconciliation
description: >-
  Use when: Auditing vendor invoices, bank statements, or partner payout PDFs against internal ERP/accounting spreadsheets. Extracts tabular data from PDF invoices, bank statements, and financial reports and reconciles line items, subtotals, and grand totals against authoritative Excel or CSV records. Produces: Extracted structured CSV/Excel table with source page_number provenance. | Kích hoạt khi cần: Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV - Trích xuất dữ liệu dạng bảng từ hóa đơn PDF, sao kê ngân hàng và báo cáo tài chính, sau đó đối soát từng dòng, tổng phụ và tổng cộng với dữ liệu chuẩn trên Excel hoặc CSV..
---

# Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets (Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-pdf-table-data-reconciliation`
> **VI Summary:** Trích xuất dữ liệu dạng bảng từ hóa đơn PDF, sao kê ngân hàng và báo cáo tài chính, sau đó đối soát từng dòng, tổng phụ và tổng cộng với dữ liệu chuẩn trên Excel hoặc CSV.

## 1. When to Use / Khi nào kích hoạt
- Auditing vendor invoices, bank statements, or partner payout PDFs against internal ERP/accounting spreadsheets.
- Digitizing multi-page PDF financial tables into structured CSV/Excel while guaranteeing zero OCR or parsing drift.
- Pinpointing exact line-item discrepancies, rounding differences, or missing rows between two financial sources.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Never trust raw PDF table extraction without mathematical tie-out checks (sum of line items == printed subtotal == grand total).
- Distinguish native vector PDFs (extractable text coordinates via pdfplumber/PyMuPDF) from scanned image PDFs (requiring OCR + stricter verification).
- Preserve exact source page numbers and row coordinates for every extracted record to enable instant auditability.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Source PDF File(s)** | Path to PDF document(s) containing target financial or operational tables. |
| **Reference Spreadsheet/CSV** | Authoritative internal ledger, ERP export, or invoice schedule. |
| **Matching Keys** | Join fields (invoice_id, sku, date, description) and tolerance threshold (e.g., $0.01). |
| **Expected Totals** | Control totals or subtotal rules printed on the PDF. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Inspect PDF Type and Table Boundaries
  - Check whether the PDF contains selectable text or scanned images; choose coordinate-based extraction (pdfplumber) or OCR.
  - Identify multi-page table continuations, repeated headers, and subtotal/total rows so they are not double-counted.

### Step 2: Extract and Normalize Tabular Data
  - Extract rows with page_number and row_index metadata; clean wrapped multi-line descriptions.
  - Parse currency strings, parentheses for negatives '(1,234.56)', and trailing minus signs into clean decimals.

### Step 3: Run Internal Mathematical Tie-Out
  - Verify that quantity * unit_price == line_total (within rounding tolerance) for each row.
  - Assert sum of extracted detail rows equals printed PDF subtotals and grand total.

### Step 4: Reconcile Against Reference Spreadsheet
  - Perform a full outer join on matching keys (or fuzzy match on date + amount + description if IDs differ).
  - Classify every row into: Exact Match, Within Tolerance, Amount Variance, PDF-Only, or Spreadsheet-Only.

### Step 5: Produce Audit Exception Report
  - Generate a reconciliation summary showing total PDF amount, total Ledger amount, net variance, and itemized exception list.
  - Export clean extracted CSV alongside the variance report.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Internal Tie-Out: ABS(SUM(extracted_line_items) - printed_grand_total) <= 0.01.
- Cross-Source Variance: Variance = PDF_Amount - Spreadsheet_Amount; flag if ABS(Variance) > tolerance.
- Never double-count 'Subtotal' or 'Brought Forward' rows printed across PDF page breaks.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Including page-break 'Subtotal' rows as line items, doubling the extracted total.
- [!] Misreading accounting parentheses '(500.00)' as positive +500.00 instead of -500.00.
- [!] OCR confusing '0' vs 'O', '1' vs 'l', or '8' vs '3' without catching it via horizontal/vertical sum tie-outs.

### Verification Checklist
- [ ] Extracted structured CSV/Excel table with source page_number provenance.
- [ ] Internal PDF mathematical tie-out verification result.
- [ ] Reconciliation summary table (Matched, Amount Variance, PDF-Only, Ledger-Only).
- [ ] Itemized exception report ready for finance or vendor follow-up.
