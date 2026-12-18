# Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets (Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV)

> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-pdf-table-data-reconciliation` | **License:** MIT

- **EN:** Extracts tabular data from PDF invoices, bank statements, and financial reports and reconciles line items, subtotals, and grand totals against authoritative Excel or CSV records.
- **VI:** **Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV** - Trích xuất dữ liệu dạng bảng từ hóa đơn PDF, sao kê ngân hàng và báo cáo tài chính, sau đó đối soát từng dòng, tổng phụ và tổng cộng với dữ liệu chuẩn trên Excel hoặc CSV.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets** (**Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Auditing vendor invoices, bank statements, or partner payout PDFs against internal ERP/accounting spreadsheets.
- Digitizing multi-page PDF financial tables into structured CSV/Excel while guaranteeing zero OCR or parsing drift.
- Pinpointing exact line-item discrepancies, rounding differences, or missing rows between two financial sources.

**Sample Prompts (EN / VI):**
- *"Use `dat-pdf-table-data-reconciliation` to execute Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets for my current project."*
- *"Áp dụng skill `dat-pdf-table-data-reconciliation` (Trích xuất và đối soát bảng tài chính từ PDF với bảng tính Excel/CSV) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never trust raw PDF table extraction without mathematical tie-out checks (sum of line items == printed subtotal == grand total).
- Distinguish native vector PDFs (extractable text coordinates via pdfplumber/PyMuPDF) from scanned image PDFs (requiring OCR + stricter verification).
- Preserve exact source page numbers and row coordinates for every extracted record to enable instant auditability.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Source PDF File(s)** | Path to PDF document(s) containing target financial or operational tables. |
| **Reference Spreadsheet/CSV** | Authoritative internal ledger, ERP export, or invoice schedule. |
| **Matching Keys** | Join fields (invoice_id, sku, date, description) and tolerance threshold (e.g., $0.01). |
| **Expected Totals** | Control totals or subtotal rules printed on the PDF. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Source PDF File(s)": "<Path to PDF document(s) containing target financ>",
  "Reference Spreadsheet/CSV": "<Authoritative internal ledger, ERP export, or in>",
  "Matching Keys": "<Join fields (invoice_id, sku, date, description)>",
  "Expected Totals": "<Control totals or subtotal rules printed on the >"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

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

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Internal Tie-Out: ABS(SUM(extracted_line_items) - printed_grand_total) <= 0.01.
- Cross-Source Variance: Variance = PDF_Amount - Spreadsheet_Amount; flag if ABS(Variance) > tolerance.
- Never double-count 'Subtotal' or 'Brought Forward' rows printed across PDF page breaks.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Including page-break 'Subtotal' rows as line items, doubling the extracted total.
- [!] Misreading accounting parentheses '(500.00)' as positive +500.00 instead of -500.00.
- [!] OCR confusing '0' vs 'O', '1' vs 'l', or '8' vs '3' without catching it via horizontal/vertical sum tie-outs.

### Verification Checklist
- [ ] Extracted structured CSV/Excel table with source page_number provenance.
- [ ] Internal PDF mathematical tie-out verification result.
- [ ] Reconciliation summary table (Matched, Amount Variance, PDF-Only, Ledger-Only).
- [ ] Itemized exception report ready for finance or vendor follow-up.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dat-pdf-table-data-reconciliation.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dat-pdf-table-data-reconciliation` (Windows) or `~/.gemini/config/plugins/dat-pdf-table-data-reconciliation` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dat-pdf-table-data-reconciliation/` into `.agents/skills/dat-pdf-table-data-reconciliation` or `.claude/skills/dat-pdf-table-data-reconciliation`.

### Repository Layout / Cấu trúc tệp
```text
dat-pdf-table-data-reconciliation/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dat-pdf-table-data-reconciliation/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
