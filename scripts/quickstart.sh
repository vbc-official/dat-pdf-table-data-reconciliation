#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="223"
SKILL_SLUG="dat-pdf-table-data-reconciliation"
REPO_URL="https://github.com/vbc-official/dat-pdf-table-data-reconciliation.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Source PDF File(s)" "Path to PDF document(s) containing target financial or operational tables."
  printf '  - %s: %s\n' "Reference Spreadsheet/CSV" "Authoritative internal ledger, ERP export, or invoice schedule."
  printf '  - %s: %s\n' "Matching Keys" "Join fields (invoice_id, sku, date, description) and tolerance threshold (e.g., $0.01)."
  printf '  - %s: %s\n' "Expected Totals" "Control totals or subtotal rules printed on the PDF."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Extracted structured CSV/Excel table with source page_number provenance."
  printf '%s\n' "2. [ ] Internal PDF mathematical tie-out verification result."
  printf '%s\n' "3. [ ] Reconciliation summary table (Matched, Amount Variance, PDF-Only, Ledger-Only)."
  printf '%s\n' "4. [ ] Itemized exception report ready for finance or vendor follow-up."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
