# Louis one-command Windows installer / updater.
# Run with: irm https://raw.githubusercontent.com/anonyemichael/Louis-Code-and-Browser-Extension/main/setup_windows.ps1 | iex
$ErrorActionPreference = "Stop"
$ProgressPreference = "Continue"
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$stageCount = 6
function Show-Stage([int]$number, [string]$message) {
    $percent = [int](($number / $stageCount) * 100)
    Write-Progress -Activity "Louis setup" -Status ("Step {0} of {1} — {2}" -f $number, $stageCount, $message) -PercentComplete $percent
    Write-Host ""
    Write-Host ("[{0}/{1}] {2}" -f $number, $stageCount, $message) -ForegroundColor Cyan
}
function Find-LouisPython {
    foreach ($candidate in @("py", "python", "python3")) {
        if (Get-Command $candidate -ErrorAction SilentlyContinue) {
            try {
                & $candidate -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" 2>$null
                if ($LASTEXITCODE -eq 0) { return $candidate }
            } catch {}
        }
    }
    return $null
}
$installRoot = Join-Path $env:LOCALAPPDATA "Louis"
$appRoot = Join-Path $installRoot "app"
$binRoot = Join-Path $installRoot "bin"
$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ("louis-setup-" + [guid]::NewGuid().ToString("N"))
$zipPath = Join-Path $tempRoot "source.zip"
$extractRoot = Join-Path $tempRoot "source"
$repoZip = "https://codeload.github.com/anonyemichael/Louis-Code-and-Browser-Extension/zip/refs/heads/main"
try {
    Write-Host ""; Write-Host "=== Louis installer ===" -ForegroundColor Cyan
    Write-Host "Installing for the current Windows user. No administrator access or Git installation is required."
    Show-Stage 1 "Checking your Windows setup"
    New-Item -ItemType Directory -Force -Path $tempRoot, $appRoot, $binRoot | Out-Null
    $python = Find-LouisPython
    if (-not $python) {
        if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
            throw "Python 3.10+ is missing and winget is unavailable. Install App Installer from Microsoft Store, then rerun this one-line installer."
        }
        Write-Host ""; Write-Host "Installing Python 3.12 for your Windows account..."
        winget install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) { throw "Python installation failed. Install Python 3.10+ and rerun this installer." }
        $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
        $machinePath = [Environment]::GetEnvironmentVariable("Path", "Machine")
        $env:Path = (@($userPath, $machinePath) | Where-Object { $_ }) -join ";"
        $python = Find-LouisPython
        if (-not $python) { throw "Python was installed but is not available in this PowerShell session. Close PowerShell, reopen it, and paste the one-line installer again." }
    }
    Show-Stage 2 "Downloading the latest Louis version"
    Invoke-WebRequest -Uri $repoZip -OutFile $zipPath -UseBasicParsing
    Expand-Archive -LiteralPath $zipPath -DestinationPath $extractRoot -Force
    $source = Get-ChildItem -LiteralPath $extractRoot -Directory | Select-Object -First 1
    if (-not $source -or -not (Test-Path (Join-Path $source.FullName "louis.py"))) {
        throw "The downloaded Louis source archive was invalid. No installation was changed."
    }
    Show-Stage 3 "Updating Louis application files"
    Write-Host "Install folder: $appRoot"
    Get-ChildItem -LiteralPath $source.FullName -Force | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $appRoot -Recurse -Force }
    Show-Stage 4 "Installing dependencies and opening Quick Connect"
    & $python (Join-Path $appRoot "install.py")
    if ($LASTEXITCODE -ne 0) { throw "Louis Python setup failed. Correct the error above and rerun this installer." }
    Show-Stage 5 "Checking installed components"
    $venvPython = Join-Path $appRoot ".venv\Scripts\python.exe"
    if (-not (Test-Path $venvPython)) { throw "The virtual-environment Python executable was not created." }
    & $venvPython -c "import rich, websockets, prompt_toolkit"
    if ($LASTEXITCODE -ne 0) { throw "Dependency verification failed (Rich, WebSockets, or paste-enabled prompt input). Rerun the installer after checking your internet connection." }
    Show-Stage 6 "Registering the louis command"
    $launcher = Join-Path $binRoot "louis.cmd"
    $launcherContent = "@echo off" + [Environment]::NewLine + '"' + $venvPython + '" "' + (Join-Path $appRoot "louis.py") + '" %*' + [Environment]::NewLine
    Set-Content -LiteralPath $launcher -Value $launcherContent -Encoding ASCII
    $setupLauncher = Join-Path $binRoot "louis-setup.cmd"
    $setupContent = "@echo off" + [Environment]::NewLine + '"' + $venvPython + '" "' + (Join-Path $appRoot "install.py") + '" --venv-run --configure-only %*' + [Environment]::NewLine
    Set-Content -LiteralPath $setupLauncher -Value $setupContent -Encoding ASCII
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $pathParts = @()
    if ($userPath) { $pathParts = @($userPath -split ";" | Where-Object { $_ }) }
    if (-not ($pathParts | Where-Object { $_.TrimEnd("\") -ieq $binRoot.TrimEnd("\") })) {
        [Environment]::SetEnvironmentVariable("Path", ((@($pathParts) + $binRoot) -join ";"), "User")
    }
    if (-not ($env:Path -split ";" | Where-Object { $_.TrimEnd("\") -ieq $binRoot.TrimEnd("\") })) {
        $env:Path = $env:Path.TrimEnd(";") + ";" + $binRoot
    }
    Write-Progress -Activity "Louis setup" -Completed
    Write-Host ""; Write-Host "Louis installed and verified." -ForegroundColor Green
    Write-Host "Application: $appRoot"
    Write-Host "Launcher:    $launcher"
    Write-Host "Key setup:   $setupLauncher"
    Write-Host "PATH:        Added to your Windows user PATH."
    Write-Host "You can now type 'louis' from any folder. Open a new terminal if this is an existing PowerShell window." -ForegroundColor Cyan
    Write-Host "Your .env settings are kept when you rerun this installer to update Louis."
}
finally {
    if (Test-Path $tempRoot) { Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue }
}
