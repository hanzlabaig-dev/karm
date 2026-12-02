$ErrorActionPreference = "Stop"

# KARM public Windows installer
# Downloads the latest karm.exe from GitHub Releases.

$repo = "psjdeveloper/karm"
$assetName = "karm.exe"
$downloadUrl = "https://github.com/$repo/releases/latest/download/$assetName"

$installDir = Join-Path $env:LOCALAPPDATA "Programs\KARM"
$destination = Join-Path $installDir "karm.exe"
$tempFile = Join-Path $env:TEMP ("karm-" + [guid]::NewGuid().ToString("N") + ".exe")

try {
    Write-Host "`nInstalling KARM..." -ForegroundColor Cyan

    # TLS 1.2 support for Windows PowerShell 5.1.
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    Write-Host "Downloading the latest KARM release..."
    Invoke-WebRequest -Uri $downloadUrl -OutFile $tempFile -UseBasicParsing

    if (-not (Test-Path -LiteralPath $tempFile)) {
        throw "The download did not create a file."
    }

    $downloadedFile = Get-Item -LiteralPath $tempFile
    if ($downloadedFile.Length -lt 100KB) {
        throw "The downloaded file is unexpectedly small. Confirm that the GitHub Release contains an asset named karm.exe."
    }

    # Verify that the downloaded file has the Windows executable header.
    $stream = [System.IO.File]::OpenRead($tempFile)
    try {
        $firstByte = $stream.ReadByte()
        $secondByte = $stream.ReadByte()
    }
    finally {
        $stream.Dispose()
    }

    if ($firstByte -ne 77 -or $secondByte -ne 90) {
        throw "The downloaded file is not a valid Windows executable."
    }

    New-Item -ItemType Directory -Path $installDir -Force | Out-Null
    Copy-Item -LiteralPath $tempFile -Destination $destination -Force

    # Add the installation directory to the current user's PATH.
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $pathEntries = @()

    if (-not [string]::IsNullOrWhiteSpace($userPath)) {
        $pathEntries = @($userPath -split ";" | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    }

    $alreadyPresent = $false
    foreach ($entry in $pathEntries) {
        if ($entry.TrimEnd("\") -ieq $installDir.TrimEnd("\")) {
            $alreadyPresent = $true
            break
        }
    }

    if (-not $alreadyPresent) {
        if ([string]::IsNullOrWhiteSpace($userPath)) {
            $newUserPath = $installDir
        }
        else {
            $newUserPath = $userPath.TrimEnd(";") + ";" + $installDir
        }

        [Environment]::SetEnvironmentVariable("Path", $newUserPath, "User")
    }

    # Also update this PowerShell process so karm works immediately.
    $processEntries = @($env:Path -split ";" | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    $processHasPath = $false

    foreach ($entry in $processEntries) {
        if ($entry.TrimEnd("\") -ieq $installDir.TrimEnd("\")) {
            $processHasPath = $true
            break
        }
    }

    if (-not $processHasPath) {
        if ([string]::IsNullOrWhiteSpace($env:Path)) {
            $env:Path = $installDir
        }
        else {
            $env:Path = $env:Path.TrimEnd(";") + ";" + $installDir
        }
    }

    Write-Host "`nKARM installed successfully!" -ForegroundColor Green
    Write-Host "Location: $destination"
    Write-Host "`nRun:"
    Write-Host "  karm"
    Write-Host "  karm setup"
    Write-Host "  karm open"
    Write-Host "`nTo update KARM, run this installer again."
}
catch {
    Write-Host "`nKARM installation failed: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check that the latest GitHub Release contains an asset named '$assetName':"
    Write-Host "https://github.com/$repo/releases/latest"
    exit 1
}
finally {
    if (Test-Path -LiteralPath $tempFile) {
        Remove-Item -LiteralPath $tempFile -Force -ErrorAction SilentlyContinue
    }
}
