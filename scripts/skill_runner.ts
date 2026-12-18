import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
