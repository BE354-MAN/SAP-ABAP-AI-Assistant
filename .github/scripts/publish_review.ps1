<#
.SYNOPSIS
  Publishes one review version: validates review_data.json, stamps the real review time,
  adds the score history and quality gate, builds the dashboard, writes the version README
  and the repository index, then optionally commits, pushes and opens the dashboard.
.DESCRIPTION
  Prints KEY=VALUE lines (VERSION, SCORE, GATE, HISTORY, DASHBOARD, WARNING, PUSH).
  The review text in review_data.json is not changed; only the metadata fields are set.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .github\scripts\publish_review.ps1 -Name ZTEST_CODE -Version v003 -Push -Open
#>
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$Repo = (Join-Path $env:USERPROFILE 'SAP-ABAP-AI-Assistant'),
    [switch]$Push,
    [switch]$Open
)

$ErrorActionPreference = 'Stop'
$script:Repo = $Repo
. (Join-Path $PSScriptRoot 'common.ps1')

$lname = $Name.ToLower()
$upper = $Name.ToUpper()
if ($lname -notmatch '^[a-z0-9_]+$') { throw "Invalid object name: $Name" }
if ($Version -notmatch '^v\d{3}$') { throw "Invalid version (expected vNNN): $Version" }

$codeDir  = Join-Path $Repo "code\$lname"
$verDir   = Join-Path $codeDir $Version
$jsonPath = Join-Path $verDir 'review_data.json'
if (-not (Test-Path -LiteralPath $jsonPath)) { throw "Missing $jsonPath. Write review_data.json first." }

# ---- 1. Validate the review data ----
$data = Read-Utf8 $jsonPath | ConvertFrom-Json
if (-not $data.report -or -not $data.report.name) { throw 'review_data.json: report.name is missing.' }
$findings = @($data.findings)
if ($findings.Count -eq 0) { throw 'review_data.json: the findings array is empty or missing.' }

$severities = @('Critical', 'High', 'Medium', 'Low')
$seen = @{}
$warnings = New-Object System.Collections.Generic.List[string]
foreach ($x in $findings) {
    $id = [string]$x.id
    if (-not $id) { throw 'review_data.json: a finding has no id.' }
    if ($seen.ContainsKey($id)) { throw "review_data.json: duplicate finding id $id." }
    $seen[$id] = $true
    if ($severities -notcontains $x.severity) { throw "${id}: invalid severity '$($x.severity)'." }
    if (-not $x.riskCode) { $warnings.Add("$id : riskCode is missing (use n/a when the finding is about missing code).") }
    if (-not $x.fixCode)  { $warnings.Add("$id : fixCode is missing (use n/a when no code change applies).") }
}
$score = [int]$data.score
if ($score -lt 0 -or $score -gt 10) { throw "score must be between 0 and 10 (found $score)." }

# ---- 2. Stable IDs: warn when an ID from the previous version now describes another finding ----
$prevFolder = @(Get-VersionFolders -CodeDir $codeDir) |
    Where-Object { ([int]$_.Name.Substring(1)) -lt ([int]$Version.Substring(1)) } |
    Select-Object -Last 1
if ($prevFolder) {
    $prevJson = Join-Path $prevFolder.FullName 'review_data.json'
    if (Test-Path -LiteralPath $prevJson) {
        $prevData = Read-Utf8 $prevJson | ConvertFrom-Json
        foreach ($p in @($prevData.findings)) {
            $cur = $findings | Where-Object { [string]$_.id -eq [string]$p.id } | Select-Object -First 1
            if ($cur -and $cur.title -ne $p.title) {
                $warnings.Add("ID $($p.id) was '$($p.title)' in $($prevFolder.Name) but is '$($cur.title)' now. Use a new ID for a different finding.")
            }
        }
    }
}

# ---- 3. Timestamp, gate and score history (from the real clock and versions.json) ----
$now   = Get-Date
$stamp = $now.ToString('yyyy-MM-dd HH:mm')
$critHigh = @($findings | Where-Object { $_.severity -eq 'Critical' -or $_.severity -eq 'High' }).Count
$gate = if ($critHigh -gt 0) { 'Fail' } else { 'Pass' }

$verFile = Join-Path $codeDir 'versions.json'
$entries = @()
if (Test-Path -LiteralPath $verFile) { $entries = Read-JsonArray (Read-Utf8 $verFile) }
$entries = @($entries | Where-Object { $_.version -ne $Version })
$entries = @($entries + [pscustomobject]@{ version = $Version; date = $stamp; score = $score; findings = $findings.Count })
$entries = @($entries | Sort-Object { [int]$_.version.Substring(1) })

$data | Add-Member -NotePropertyName version    -NotePropertyValue $Version -Force
$data | Add-Member -NotePropertyName reviewedAt -NotePropertyValue $stamp -Force
$data.report | Add-Member -NotePropertyName date -NotePropertyValue $now.ToString('yyyy-MM-dd') -Force
$data | Add-Member -NotePropertyName gate    -NotePropertyValue $gate -Force
$data | Add-Member -NotePropertyName history -NotePropertyValue $entries -Force

Write-Utf8NoBom $jsonPath ($data | ConvertTo-Json -Depth 20)
$check = Read-Utf8 $jsonPath | ConvertFrom-Json
if (@($check.findings).Count -ne $findings.Count) { throw 'The JSON check failed after writing review_data.json.' }

# ---- 4. Dashboard (template copied unchanged, JSON inserted) ----
$dash  = Join-Path $verDir ($lname + '_review_dashboard.html')
$build = Join-Path $Repo '.github\templates\build_dashboard.ps1'
$prevEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
$buildOut = & powershell -NoProfile -ExecutionPolicy Bypass -File $build -Json $jsonPath -Out $dash 2>&1 | ForEach-Object { "$_" }
$buildCode = $LASTEXITCODE
$ErrorActionPreference = $prevEap
if ($buildCode -ne 0) { throw "Dashboard build failed: $($buildOut -join ' ')" }

# ---- 5. Version README and repository index ----
$counts = @{}
foreach ($s in $severities) { $counts[$s] = @($findings | Where-Object { $_.severity -eq $s }).Count }
$level = [string]$data.overall.qualityLevel
$readme = "{0} | {1} | score {2}/10 | {3} | Findings: Critical {4}, High {5}, Medium {6}, Low {7}`r`n" -f `
    $Version, $stamp, $score, $level, $counts['Critical'], $counts['High'], $counts['Medium'], $counts['Low']
Write-Utf8NoBom (Join-Path $verDir 'README.md') $readme

Write-Utf8NoBom $verFile (ConvertTo-Json -InputObject $entries -Depth 5)

$row = "| {0} | {1} | {2} | {3} | {4} / 10 | {5} | [dashboard]({6}/{2}/{7}) |" -f `
    $upper, $data.report.source, $Version, $stamp, $score, $level, $lname, ($lname + '_review_dashboard.html')
Update-ReviewIndex -Path (Join-Path $Repo 'code\README.md') -ObjectName $upper -Row $row

# ---- 6. Commit and push the review outputs ----
$pushStatus = 'NOT_REQUESTED'
if ($Push) {
    try {
        Invoke-Git @('add', "code/$lname", 'code/README.md') | Out-Null
        $staged = Invoke-Git @('diff', '--cached', '--name-only')
        if ($staged) {
            Invoke-Git @('commit', '-m', "Review $upper $Version") | Out-Null
            Invoke-Git @('push') | Out-Null
            $pushStatus = 'OK'
        }
        else { $pushStatus = 'NOTHING_TO_COMMIT' }
    }
    catch { $pushStatus = 'FAILED: ' + $_.Exception.Message }
}

Write-Output "VERSION=$Version"
Write-Output "SCORE=$score"
Write-Output "GATE=$gate"
Write-Output "HISTORY=$($entries.Count) versions"
Write-Output "DASHBOARD=$dash"
foreach ($w in $warnings) { Write-Output "WARNING=$w" }
Write-Output "PUSH=$pushStatus"

if ($Open) { Start-Process -FilePath $dash }
