# Shared helpers for the review scripts (Windows PowerShell 5.1 compatible).
# Dot-source this file from a script that sets $script:Repo first.

function Write-Utf8NoBom {
    param([string]$Path, [string]$Text)
    [IO.File]::WriteAllText($Path, $Text, (New-Object Text.UTF8Encoding($false)))
}

function Read-Utf8 {
    param([string]$Path)
    [IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8)
}

# Parses a JSON array. PowerShell 5.1 emits a top-level array as one item when it is piped,
# so the text is parsed into a variable first and returned as a plain array.
function Read-JsonArray {
    param([string]$Text)
    $parsed = ConvertFrom-Json -InputObject $Text
    if ($null -eq $parsed) { return ,@() }
    return ,@($parsed)
}

function Test-SameBytes {
    param([string]$SourceFile, [string]$TargetFile)
    if (-not (Test-Path -LiteralPath $TargetFile)) { return $false }
    $a = [IO.File]::ReadAllBytes($SourceFile)
    $b = [IO.File]::ReadAllBytes($TargetFile)
    if ($a.Length -ne $b.Length) { return $false }
    for ($i = 0; $i -lt $a.Length; $i++) {
        if ($a[$i] -ne $b[$i]) { return $false }
    }
    return $true
}

# Returns the vNNN folders of an object, oldest first.
function Get-VersionFolders {
    param([string]$CodeDir)
    if (-not (Test-Path -LiteralPath $CodeDir)) { return @() }
    @(Get-ChildItem -LiteralPath $CodeDir -Directory |
        Where-Object { $_.Name -match '^v\d{3}$' } |
        Sort-Object { [int]$_.Name.Substring(1) })
}

# Runs git in $script:Repo. Throws when git returns a non-zero exit code.
function Invoke-Git {
    param([string[]]$Arguments)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'   # git writes progress to stderr; rely on the exit code
    try {
        $out = @(& git -C $script:Repo @Arguments 2>&1 | ForEach-Object { "$_" })
        $code = $LASTEXITCODE
    }
    finally { $ErrorActionPreference = $prev }
    if ($code -ne 0) { throw "git $($Arguments -join ' ') failed (exit $code): $($out -join ' ')" }
    return $out
}

# Adds or replaces the row of one object in code\README.md (rows sorted by object name).
function Update-ReviewIndex {
    param([string]$Path, [string]$ObjectName, [string]$Row)
    $header    = '| Object | Source file | Latest version | Reviewed | Score | Quality level | Dashboard |'
    $separator = '|---|---|---|---|---|---|---|'

    if (Test-Path -LiteralPath $Path) { $lines = @((Read-Utf8 $Path) -split "`r?`n") }
    else { $lines = @('# Reviewed code', '') }

    $headerIdx = -1
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i].Trim().StartsWith('| Object |')) { $headerIdx = $i; break }
    }

    $before = New-Object System.Collections.Generic.List[string]
    $after  = New-Object System.Collections.Generic.List[string]
    $rows   = @{}

    if ($headerIdx -lt 0) {
        foreach ($l in $lines) { $before.Add($l) }
    }
    else {
        for ($i = 0; $i -lt $headerIdx; $i++) { $before.Add($lines[$i]) }
        $i = $headerIdx + 2
        while ($i -lt $lines.Count -and $lines[$i].Trim().StartsWith('|')) {
            $cell = $lines[$i].Trim().Trim('|').Split('|')[0].Trim()
            if ($cell) { $rows[$cell] = $lines[$i] }
            $i++
        }
        for ($j = $i; $j -lt $lines.Count; $j++) { $after.Add($lines[$j]) }
    }
    $rows[$ObjectName] = $Row

    $out = New-Object System.Collections.Generic.List[string]
    $out.AddRange($before)
    if ($before.Count -gt 0 -and $before[$before.Count - 1].Trim() -ne '') { $out.Add('') }
    $out.Add($header)
    $out.Add($separator)
    foreach ($k in ($rows.Keys | Sort-Object)) { $out.Add($rows[$k]) }
    if ($after.Count -gt 0) {
        if ($after[0].Trim() -ne '') { $out.Add('') }
        $out.AddRange($after)
    }
    Write-Utf8NoBom $Path (($out -join "`r`n").TrimEnd() + "`r`n")
}
