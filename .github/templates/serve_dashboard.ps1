<#
.SYNOPSIS
  Serves <repo>\code over http://localhost:<Port>/ and opens a review dashboard in live mode.

.DESCRIPTION
  - Starts a small read-only HTTP server (localhost only) in a hidden background process,
    unless one is already listening on the port.
  - Opens <Dashboard>?data=review_data.json in the default browser. The dashboard then polls
    review_data.json every 3 seconds and re-renders when /review rewrites it.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .github\templates\serve_dashboard.ps1 -Name ztest_code -Version v003
#>
param(
    [string]$Name,
    [string]$Version,
    [int]$Port = 8765,
    [switch]$NoBrowser,
    [switch]$Serve,      # internal: run the server loop in this process
    [string]$Root        # internal: folder to serve
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $Root) { $Root = Join-Path $repo 'code' }

function Test-Port([int]$p) {
    $c = New-Object Net.Sockets.TcpClient
    try { $c.Connect('127.0.0.1', $p); return $true } catch { return $false } finally { $c.Close() }
}

if ($Serve) {
    $rootFull = [IO.Path]::GetFullPath($Root).TrimEnd('\') + '\'
    $types = @{ '.html'='text/html; charset=utf-8'; '.json'='application/json; charset=utf-8';
                '.md'='text/plain; charset=utf-8'; '.css'='text/css'; '.js'='text/javascript' }
    $listener = New-Object Net.HttpListener
    $listener.Prefixes.Add("http://localhost:$Port/")
    $listener.Start()
    while ($listener.IsListening) {
        $ctx = $listener.GetContext()
        $res = $ctx.Response
        try {
            $rel  = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath.TrimStart('/')).Replace('/', '\')
            $path = [IO.Path]::GetFullPath((Join-Path $rootFull $rel))
            if ($ctx.Request.HttpMethod -ne 'GET') { $res.StatusCode = 405 }
            elseif (-not $path.StartsWith($rootFull, [StringComparison]::OrdinalIgnoreCase)) { $res.StatusCode = 403 }
            elseif (-not (Test-Path $path -PathType Leaf)) { $res.StatusCode = 404 }
            else {
                $ext = [IO.Path]::GetExtension($path).ToLower()
                $res.ContentType = if ($types[$ext]) { $types[$ext] } else { 'application/octet-stream' }
                $res.Headers['Cache-Control'] = 'no-store'
                $bytes = [IO.File]::ReadAllBytes($path)
                $res.ContentLength64 = $bytes.Length
                $res.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } catch { $res.StatusCode = 500 } finally { $res.Close() }
    }
    return
}

if (-not (Test-Port $Port)) {
    Start-Process powershell -WindowStyle Hidden -ArgumentList @(
        '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"",
        '-Serve', '-Port', $Port, '-Root', "`"$Root`"")
    for ($i = 0; $i -lt 20 -and -not (Test-Port $Port); $i++) { Start-Sleep -Milliseconds 250 }
    if (-not (Test-Port $Port)) { throw "Dashboard server did not start on port $Port." }
    Write-Output "Dashboard server started: http://localhost:$Port/ (serving $Root)"
} else {
    Write-Output "Dashboard server already running: http://localhost:$Port/"
}

if ($Name -and $Version) {
    $url = "http://localhost:$Port/$Name/$Version/${Name}_review_dashboard.html?data=review_data.json"
    Write-Output "Live dashboard: $url"
    if (-not $NoBrowser) { Start-Process $url }
}
