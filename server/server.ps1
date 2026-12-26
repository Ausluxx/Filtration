# Filtration local server for Windows. Uses only what ships with Windows (PowerShell 5.1 or later).
# It listens on localhost only, serves the app folder, and keeps your work in the userdata folder.
param([int]$Port = 8765, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$app = Join-Path $root 'app'
$sep = [IO.Path]::DirectorySeparatorChar
$userdata = Join-Path $root 'userdata'; $docs = Join-Path $userdata 'docs'; $backups = Join-Path $userdata 'backups'
$types = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript; charset=utf-8'; '.mjs'='text/javascript; charset=utf-8'; '.css'='text/css; charset=utf-8'; '.json'='application/json; charset=utf-8'; '.md'='text/plain; charset=utf-8'; '.py'='text/plain; charset=utf-8'; '.csv'='text/csv; charset=utf-8'; '.wasm'='application/wasm'; '.woff2'='font/woff2'; '.svg'='image/svg+xml'; '.png'='image/png'; '.zip'='application/zip'; '.whl'='application/zip'; '.webmanifest'='application/manifest+json' }

function Test-Filtration([int]$p) {
  try { $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 -Uri "http://localhost:$p/api/info"; return ($r.Content -like '*"app":"filtration"*') } catch { return $false }
}
if (-not (Test-Path (Join-Path $app 'index.html'))) { Write-Host 'The app folder is missing. Extract the whole ZIP file first, then start Filtration again.'; exit 1 }

$listener = $null
foreach ($p in $Port..($Port + 9)) {
  if (Test-Filtration $p) { Write-Host "Filtration is already running at http://localhost:$p"; if (-not $NoBrowser) { Start-Process "http://localhost:$p" }; exit 0 }
  try { $l = New-Object System.Net.HttpListener; $l.Prefixes.Add("http://localhost:$p/"); $l.Start(); $listener = $l; $Port = $p; break } catch { }
}
if (-not $listener) { Write-Host "Ports $Port to $($Port + 9) are all in use. Close other local servers and try again."; exit 1 }

$canStore = $true
try {
  [void][IO.Directory]::CreateDirectory($docs); [void][IO.Directory]::CreateDirectory($backups)
  # one automatic copy per day, the newest fourteen are kept
  $today = Join-Path $backups (Get-Date -Format 'yyyy-MM-dd')
  if ((-not (Test-Path $today)) -and (Get-ChildItem -LiteralPath $docs -Filter '*.json' | Select-Object -First 1)) { Copy-Item -LiteralPath $docs -Destination $today -Recurse }
  Get-ChildItem -LiteralPath $backups -Directory | Sort-Object Name -Descending | Select-Object -Skip 14 | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Recurse -Force }
} catch { $canStore = $false; Write-Host 'This folder is read-only, so your work will be saved in the browser only.' }

$pending = New-Object System.Collections.ArrayList
function Finish($write, $res) { try { $write.GetAwaiter().GetResult(); $res.Close() } catch { try { $res.Abort() } catch { } } }
function Sweep { foreach ($x in @($pending)) { if ($x[0].IsCompleted) { $pending.Remove($x); Finish $x[0] $x[1] } } }
function Send([object]$res, [int]$code, [string]$type, [byte[]]$bytes, [bool]$head) {
  $res.StatusCode = $code; $res.ContentType = $type; $res.Headers['Cache-Control'] = 'no-cache'; $res.Headers['X-Content-Type-Options'] = 'nosniff'
  $res.ContentLength64 = $bytes.Length
  if ($head -or $bytes.Length -eq 0) { $res.Close(); return }
  # Do not wait until the browser has read everything: one unread download would block all other requests.
  $write = $res.OutputStream.WriteAsync($bytes, 0, $bytes.Length)
  if ($write.IsCompleted) { Finish $write $res } else { [void]$pending.Add(@($write, $res)) }
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Text([string]$s) { return ,$utf8.GetBytes($s) }

Write-Host ''; Write-Host "  Filtration is running at http://localhost:$Port"; if ($canStore) { Write-Host "  Your work is saved in $userdata" }; Write-Host '  Keep this window open while you study. Close it to stop.'; Write-Host ''
if (-not $NoBrowser) { Start-Process "http://localhost:$Port" }

try {
  while ($listener.IsListening) {
    if ($pending.Count) { Sweep }; $task = $listener.GetContextAsync(); while (-not $task.AsyncWaitHandle.WaitOne($(if ($pending.Count) { 5 } else { 250 }))) { if ($pending.Count) { Sweep } }
    $ctx = $task.GetAwaiter().GetResult(); $req = $ctx.Request; $res = $ctx.Response
    try {
      $path = [Uri]::UnescapeDataString($req.Url.AbsolutePath); $head = $req.HttpMethod -eq 'HEAD'
      if ($req.UserHostName -ne "localhost:$Port") { Send $res 403 'text/plain' (Text 'Forbidden') $head; continue }
      if ($path -eq '/api/info') {
        $py = (Test-Path (Join-Path $app 'vendor/pyodide/pyodide-lock.json')).ToString().ToLower()
        Send $res 200 $types['.json'] (Text ('{"app":"filtration","server":"powershell","pyodide":' + $py + ',"store":' + $canStore.ToString().ToLower() + ',"folder":' + (ConvertTo-Json $userdata) + '}')) $head
      } elseif ($path -eq '/api/docs' -and $canStore) {
        $sb = New-Object System.Text.StringBuilder; [void]$sb.Append('{'); $first = $true
        foreach ($f in Get-ChildItem -LiteralPath $docs -Filter '*.json') { $t = [IO.File]::ReadAllText($f.FullName, $utf8); if ($t.StartsWith('{') -and $t.EndsWith('}')) { if (-not $first) { [void]$sb.Append(',') }; $first = $false; [void]$sb.Append('"' + $f.BaseName + '":' + $t) } }
        [void]$sb.Append('}'); Send $res 200 $types['.json'] (Text $sb.ToString()) $head
      } elseif ($path -cmatch '^/api/doc/([A-Za-z0-9_-]{1,100})$' -and $req.HttpMethod -eq 'PUT' -and $canStore) {
        $key = $Matches[1]
        # the custom header cannot be sent by other websites without a permission check that this server never grants
        if ($req.Headers['X-Filtration'] -ne '1' -or $req.ContentLength64 -lt 2 -or $req.ContentLength64 -gt 30MB) { Send $res 400 'text/plain' (Text 'Bad request') $false; continue }
        $ms = New-Object IO.MemoryStream; $req.InputStream.CopyTo($ms); $file = Join-Path $docs ($key + '.json'); $tmp = $file + '.tmp'
        [IO.File]::WriteAllBytes($tmp, $ms.ToArray()); if ([IO.File]::Exists($file)) { [IO.File]::Delete($file) }; [IO.File]::Move($tmp, $file); Send $res 200 $types['.json'] (Text '{"ok":true}') $false
      } elseif ($req.HttpMethod -ne 'GET' -and -not $head) { Send $res 405 'text/plain' (Text 'Method not allowed') $false
      } else {
        if ($path.EndsWith('/')) { $path += 'index.html' }
        $file = [IO.Path]::GetFullPath((Join-Path $app $path.TrimStart('/')))
        if ((-not $file.StartsWith($app + $sep)) -or (-not [IO.File]::Exists($file))) { Send $res 404 'text/plain' (Text 'Not found') $head; continue }
        $type = $types[[IO.Path]::GetExtension($file).ToLower()]; if (-not $type) { $type = 'application/octet-stream' }
        Send $res 200 $type ([IO.File]::ReadAllBytes($file)) $head
      }
    } catch { try { $res.Abort() } catch { } }
  }
} finally { $listener.Stop() }
