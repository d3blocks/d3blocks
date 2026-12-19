# clean_repo.ps1

# Directories to remove
$patterns = @(
    "*.egg-info",
    "dist",
    "build",
    ".pytest_cache",
    "__pycache__"
)

# Directories to exclude from recursive scanning
$exclude = @(
    ".venv",
    "venv",
    "env",
    "virtualenv"
)

$root = Get-Location

Write-Host "Working directory: $root" -ForegroundColor Cyan
Write-Host ""

# Find directories to clean, skipping excluded directories
$folders = @(
    Get-ChildItem -Path $root -Directory -Recurse -Force |
    Where-Object {
        $_.FullName -notmatch '[\\/](\.venv|venv|env|virtualenv)([\\/]|$)' -and
        $patterns | Where-Object {
            $_ -eq $_.Name
        }
    }
)

# Match directory names against cleanup patterns
$folders = Get-ChildItem -Path $root -Directory -Recurse -Force |
    Where-Object {
        $_.Name -like "*.egg-info" -or
        $_.Name -in @("dist", "build", ".pytest_cache", "__pycache__")
    } |
    Where-Object {
        $path = $_.FullName
        -not ($exclude | Where-Object {
            $path -match "[\\/]" + [regex]::Escape($_) + "([\\/]|$)"
        })
    }

if (-not $folders) {
    Write-Host "No directories found to clean." -ForegroundColor Green
    Read-Host "Press Enter to exit"
    exit 0
}

# Show directories
Write-Host "The following directories will be removed:" -ForegroundColor Yellow
Write-Host ""

foreach ($folder in $folders) {
    Write-Host "  $($folder.FullName)"
}

Write-Host ""

$answer = Read-Host "Press Enter to continue, or N/Q to abort"

if ($answer -match "^[nq]$") {
    Write-Host ""
    Write-Host "Cleanup cancelled." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 0
}

Write-Host ""
Write-Host "Cleaning..." -ForegroundColor Cyan

foreach ($folder in $folders) {
    Write-Host "Removing: $($folder.FullName)"
    Remove-Item -LiteralPath $folder.FullName -Recurse -Force
}

Write-Host ""
Write-Host "Done." -ForegroundColor Green

Read-Host "Press Enter to exit"
