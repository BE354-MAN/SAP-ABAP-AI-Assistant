<#
.SYNOPSIS
  Saves an SAP source file as the next review version (code\<name>\vNNN\) in the repository.
.DESCRIPTION
  Pulls the repository, compares the source with the latest version and, only when it changed,
  copies it into a new version folder. Prints KEY=VALUE lines:
  VERSION, STATUS (NEW or NO_CHANGE), PREVIOUS, FOLDER and PUSH.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .github\scripts\save_version.ps1 -Name ZTEST_CODE -SourcePath "C:\SAP\ztest_code.asprog" -Push
#>
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [Parameter(Mandatory = $true)][string]$SourcePath,
    [string]$Repo = (Join-Path $env:USERPROFILE 'SAP-ABAP-AI-Assistant'),
    [switch]$NoPull,
    [switch]$Push
)

$ErrorActionPreference = 'Stop'
$script:Repo = $Repo
. (Join-Path $PSScriptRoot 'common.ps1')

$lname = $Name.ToLower()
if ($lname -notmatch '^[a-z0-9_]+$') { throw "Invalid object name: $Name" }
if (-not (Test-Path -LiteralPath $SourcePath)) { throw "Source file not found: $SourcePath" }
$file = [IO.Path]::GetFileName($SourcePath)

if (-not (Test-Path -LiteralPath (Join-Path $Repo '.git'))) {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & git clone 'https://github.com/BE354-MAN/SAP-ABAP-AI-Assistant.git' $Repo 2>&1 | ForEach-Object { "$_" } | Out-Host
    $code = $LASTEXITCODE
    $ErrorActionPreference = $prev
    if ($code -ne 0) { throw 'git clone failed. Check the network and GitHub access.' }
}

if (-not $NoPull) { Invoke-Git @('pull') | Out-Null }

$codeDir = Join-Path $Repo "code\$lname"
$folders = @(Get-VersionFolders -CodeDir $codeDir)
$last = if ($folders.Count -gt 0) { $folders[$folders.Count - 1] } else { $null }

if ($last -and (Test-SameBytes -SourceFile $SourcePath -TargetFile (Join-Path $last.FullName $file))) {
    Write-Output "VERSION=$($last.Name)"
    Write-Output 'STATUS=NO_CHANGE'
    Write-Output "PREVIOUS=$($last.Name)"
    Write-Output "FOLDER=$($last.FullName)"
    return
}

$number = if ($last) { ([int]$last.Name.Substring(1)) + 1 } else { 1 }
$newVersion = 'v{0:D3}' -f $number
$dest = Join-Path $codeDir $newVersion
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$target = Join-Path $dest $file
Copy-Item -LiteralPath $SourcePath -Destination $target
if (-not (Test-SameBytes -SourceFile $SourcePath -TargetFile $target)) {
    throw 'Copy check failed: the saved file differs from the source.'
}

$pushStatus = 'NOT_REQUESTED'
if ($Push) {
    try {
        Invoke-Git @('add', "code/$lname") | Out-Null
        $staged = Invoke-Git @('diff', '--cached', '--name-only')
        if ($staged) {
            Invoke-Git @('commit', '-m', ("Add {0} {1} source" -f $Name.ToUpper(), $newVersion)) | Out-Null
            Invoke-Git @('push') | Out-Null
            $pushStatus = 'OK'
        }
        else { $pushStatus = 'NOTHING_TO_COMMIT' }
    }
    catch { $pushStatus = 'FAILED: ' + $_.Exception.Message }
}

Write-Output "VERSION=$newVersion"
Write-Output 'STATUS=NEW'
Write-Output ("PREVIOUS={0}" -f $(if ($last) { $last.Name } else { 'none' }))
Write-Output "FOLDER=$dest"
Write-Output "PUSH=$pushStatus"
