<#
.SYNOPSIS
PowerShell runner for standalone skill repository dat-pdf-table-data-reconciliation.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dat-pdf-table-data-reconciliation'
)

$ErrorActionPreference = 'Stop'
$SkillId = '223'
$SkillSlug = 'dat-pdf-table-data-reconciliation'
$RepoUrl = 'https://github.com/vbc-official/dat-pdf-table-data-reconciliation.git'

$RequiredInputs = @(
    @{ Field = 'Source PDF File(s)'; Detail = 'Path to PDF document(s) containing target financial or operational tables.' },
    @{ Field = 'Reference Spreadsheet/CSV'; Detail = 'Authoritative internal ledger, ERP export, or invoice schedule.' },
    @{ Field = 'Matching Keys'; Detail = 'Join fields (invoice_id, sku, date, description) and tolerance threshold (e.g., $0.01).' },
    @{ Field = 'Expected Totals'; Detail = 'Control totals or subtotal rules printed on the PDF.' }
)
$Checklist = @(
    'Extracted structured CSV/Excel table with source page_number provenance.',
    'Internal PDF mathematical tie-out verification result.',
    'Reconciliation summary table (Matched, Amount Variance, PDF-Only, Ledger-Only).',
    'Itemized exception report ready for finance or vendor follow-up.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Extracting and Reconciling Financial Tables from PDFs vs Spreadsheets'
            Category = 'Data Analytics & Spreadsheets'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
