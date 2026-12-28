param([string]$Python = "python")
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
& $Python (Join-Path $Root "install.py")
if ($LASTEXITCODE -ne 0) { throw "Louis installation failed." }
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$Entry = Join-Path $Root "louis.py"
$Parent = Split-Path -Parent $PROFILE
New-Item -ItemType Directory -Force -Path $Parent | Out-Null
if (!(Test-Path $PROFILE)) { New-Item -ItemType File -Path $PROFILE | Out-Null }
$Start = "# BEGIN LOUIS CLI"
$End = "# END LOUIS CLI"
$Body = Get-Content -Raw -LiteralPath $PROFILE
if ($null -eq $Body) { $Body = "" }
$Body = [regex]::Replace($Body, "(?ms)^# BEGIN LOUIS CLI.*?^# END LOUIS CLI\s*", "")
$PyEsc = $Py.Replace("'", "''")
$EntryEsc = $Entry.Replace("'", "''")
$Block = "`n$Start`nfunction louis { & '$PyEsc' '$EntryEsc' @args }`n$End`n"
Set-Content -LiteralPath $PROFILE -Value ($Body + $Block) -Encoding UTF8
Write-Host "Louis installed. Open a new PowerShell window, then type louis."
