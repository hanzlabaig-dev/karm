
$ErrorActionPreference = "Stop"

$installDir = Join-Path $env:LOCALAPPDATA "Programs\KARM"
$sourceExe = Join-Path $PSScriptRoot "dist\karm.exe"
$destinationExe = Join-Path $installDir "karm.exe"

Write-Host "`nInstalling KARM..." -ForegroundColor Cyan

# Check executable
if (-not (Test-Path $sourceExe)) {
    Write-Host "Error: dist\karm.exe was not found." -ForegroundColor Red
    Write-Host "Build KARM first using PyInstaller."
    exit 1
}

# Create installation directory
New-Item -ItemType Directory -Force -Path $installDir | Out-Null

# Copy executable
Copy-Item $sourceExe $destinationExe -Force

# Read existing user PATH
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")

if (-not $userPath) {
    $userPath = ""
}

# Add KARM to PATH if not already present
$paths = $userPath -split ";" | Where-Object { $_ }

if ($paths -notcontains $installDir) {
    $newPath = if ($userPath) {
        "$userPath;$installDir"
    } else {
        $installDir
    }

    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
}

# Update current PowerShell session too
if (($env:Path -split ";") -notcontains $installDir) {
    $env:Path += ";$installDir"
}

Write-Host "`nKARM installed successfully!" -ForegroundColor Green
Write-Host "Installation: $installDir"
Write-Host "`nRun these commands:"
Write-Host "  karm"
Write-Host "  karm setup"
Write-Host "  karm open"
