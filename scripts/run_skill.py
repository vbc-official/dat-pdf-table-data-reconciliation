#!/usr/bin/env python3
"""Python runner and input validator for dat-pdf-table-data-reconciliation."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "223",
  "slug": "dat-pdf-table-data-reconciliation",
  "title": "Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets",
  "description": "Extracts tabular data from PDF invoices, bank statements, and financial reports and reconciles line items, subtotals, and grand totals against authoritative Excel or CSV records.",
  "category": "Data Analytics & Spreadsheets",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Source PDF File(s)",
      "detail": "Path to PDF document(s) containing target financial or operational tables."
    },
    {
      "field": "Reference Spreadsheet/CSV",
      "detail": "Authoritative internal ledger, ERP export, or invoice schedule."
    },
    {
      "field": "Matching Keys",
      "detail": "Join fields (invoice_id, sku, date, description) and tolerance threshold (e.g., $0.01)."
    },
    {
      "field": "Expected Totals",
      "detail": "Control totals or subtotal rules printed on the PDF."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Inspect PDF Type and Table Boundaries",
      "actions": [
        "Check whether the PDF contains selectable text or scanned images; choose coordinate-based extraction (pdfplumber) or OCR.",
        "Identify multi-page table continuations, repeated headers, and subtotal/total rows so they are not double-counted."
      ]
    },
    {
      "stepTitle": "Extract and Normalize Tabular Data",
      "actions": [
        "Extract rows with page_number and row_index metadata; clean wrapped multi-line descriptions.",
        "Parse currency strings, parentheses for negatives '(1,234.56)', and trailing minus signs into clean decimals."
      ]
    },
    {
      "stepTitle": "Run Internal Mathematical Tie-Out",
      "actions": [
        "Verify that quantity * unit_price == line_total (within rounding tolerance) for each row.",
        "Assert sum of extracted detail rows equals printed PDF subtotals and grand total."
      ]
    },
    {
      "stepTitle": "Reconcile Against Reference Spreadsheet",
      "actions": [
        "Perform a full outer join on matching keys (or fuzzy match on date + amount + description if IDs differ).",
        "Classify every row into: Exact Match, Within Tolerance, Amount Variance, PDF-Only, or Spreadsheet-Only."
      ]
    },
    {
      "stepTitle": "Produce Audit Exception Report",
      "actions": [
        "Generate a reconciliation summary showing total PDF amount, total Ledger amount, net variance, and itemized exception list.",
        "Export clean extracted CSV alongside the variance report."
      ]
    }
  ],
  "rules": [
    "Internal Tie-Out: ABS(SUM(extracted_line_items) - printed_grand_total) <= 0.01.",
    "Cross-Source Variance: Variance = PDF_Amount - Spreadsheet_Amount; flag if ABS(Variance) > tolerance.",
    "Never double-count 'Subtotal' or 'Brought Forward' rows printed across PDF page breaks."
  ],
  "pitfalls": [
    "Including page-break 'Subtotal' rows as line items, doubling the extracted total.",
    "Misreading accounting parentheses '(500.00)' as positive +500.00 instead of -500.00.",
    "OCR confusing '0' vs 'O', '1' vs 'l', or '8' vs '3' without catching it via horizontal/vertical sum tie-outs."
  ],
  "checklist": [
    "Extracted structured CSV/Excel table with source page_number provenance.",
    "Internal PDF mathematical tie-out verification result.",
    "Reconciliation summary table (Matched, Amount Variance, PDF-Only, Ledger-Only).",
    "Itemized exception report ready for finance or vendor follow-up."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
