param([string]$Python = "python")
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
function Find-LouisPython {
    foreach ($cmd in @("py", "python", "python3")) {
        if (Get-Command $cmd -ErrorAction SilentlyContinue) {
            try {
                & $cmd -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" 2>$null
                if ($LASTEXITCODE -eq 0) { return $cmd }
            } catch {}
        }
    }
    return $null
}
$Python = Find-LouisPython
if (!$Python) {
    if (!(Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "Python 3.10+ is required. Install Windows App Installer (winget), then rerun setup."
    }
    Write-Host "Installing Python 3.12 for the current user..."
    winget install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw "Python installation failed." }
    $userPath = [Environment]::GetEnvironmentVariable("Path","User")
    $machinePath = [Environment]::GetEnvironmentVariable("Path","Machine")
    $env:Path = (@($userPath, $machinePath) | Where-Object { $_ }) -join ";"
    $Python = Find-LouisPython
    if (!$Python) { throw "Python installed but not detected. Open a new PowerShell window and rerun setup." }
}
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
