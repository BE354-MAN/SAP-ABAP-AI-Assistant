<#
.SYNOPSIS
  Builds <name>_review_dashboard.html from <name>_review_data.json using review_dashboard_template.html.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .github\templates\build_dashboard.ps1 -Json zreport_test_review_data.json

  The template (logo, black/green theme, Word download, live mode) is copied unchanged;
  only the review data is inserted into <script id="review-data">.
#>
param(
    [Parameter(Mandatory = $true)][string]$Json,
    [string]$Out
)

$ErrorActionPreference = 'Stop'

$template = Join-Path $PSScriptRoot 'review_dashboard_template.html'
$marker   = '<script id="review-data" type="application/json"></script>'

$jsonPath = (Resolve-Path $Json).Path
$data     = [IO.File]::ReadAllText($jsonPath, [Text.Encoding]::UTF8)

# Validate the JSON before building.
try { $parsed = $data | ConvertFrom-Json } catch { throw "Invalid JSON in ${jsonPath}: $($_.Exception.Message)" }
if (-not $parsed.findings) { throw "JSON in $jsonPath has no 'findings' array." }

if (-not $Out) {
    $dir  = Split-Path $jsonPath -Parent
    $name = [IO.Path]::GetFileName($jsonPath) -replace '_review_data\.json$', '' -replace '\.json$', ''
    $Out  = Join-Path $dir ($name + '_review_dashboard.html')
}

$html = [IO.File]::ReadAllText($template, [Text.Encoding]::UTF8)
if (-not $html.Contains($marker)) { throw "Marker '$marker' not found in $template" }

# Prevent the JSON from closing the script tag.
$payload = $data.Replace('</', '<\/')
$html = $html.Replace($marker, '<script id="review-data" type="application/json">' + "`n" + $payload + "`n" + '</script>')

[IO.File]::WriteAllText($Out, $html, (New-Object Text.UTF8Encoding($false)))
Write-Output "Dashboard written: $Out"
