    if (-not $alreadyPresent) {
        $newUserPath = if ([string]::IsNullOrWhiteSpace($userPath)) {
            $installDir
        } else {
            $userPath.TrimEnd(";") + ";" + $installDir
        }

        [Environment]::SetEnvironmentVariable("Path", $newUserPath, "User")
    }

    # Make "karm" available in this PowerShell session immediately too.
    $processEntries = @($env:Path -split ";" | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    $processHasPath = $false
    foreach ($entry in $processEntries) {
        if ($entry.TrimEnd("\") -ieq $installDir.TrimEnd("\")) {
            $processHasPath = $true
            break
        }
    }

    if (-not $processHasPath) {
        $env:Path = $env:Path.TrimEnd(";") + ";" + $installDir
    }

    Write-Host "`nKARM installed successfully!" -ForegroundColor Green
    Write-Host "Location: $destination"
    Write-Host "`nTry these commands:"
    Write-Host "  karm"
    Write-Host "  karm setup"
    Write-Host "  karm open"
    Write-Host "`nTo update KARM later, run this installer again."
}
catch {
    Write-Host "`nKARM installation failed: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Check that the latest GitHub Release has an asset named '$assetName':"
    Write-Host "https://github.com/$repo/releases/latest"
    exit 1
}
finally {
    if (Test-Path -LiteralPath $tempFile) {
        Remove-Item -LiteralPath $tempFile -Force -ErrorAction SilentlyContinue
    }
}
