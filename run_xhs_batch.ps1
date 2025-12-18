param(
    [int]$MaxNotes = 5,
    [int]$DelaySeconds = 10
)

$KeywordFile = "xhs_keywords.txt"
$LogDir = "logs"
$CompletedFile = "$LogDir\completed_keywords.txt"

if (!(Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir | Out-Null
}

$CompletedKeywords = @()
if (Test-Path $CompletedFile) {
    $CompletedKeywords = Get-Content $CompletedFile
}

if (!(Test-Path $KeywordFile)) {
    Write-Host "ERROR: Keyword file not found: $KeywordFile" -ForegroundColor Red
    exit 1
}

$AllKeywords = Get-Content -Path $KeywordFile -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
$PendingKeywords = $AllKeywords | Where-Object { $_ -notin $CompletedKeywords }

Write-Host "Total keywords: $($AllKeywords.Count)"
Write-Host "Completed: $($CompletedKeywords.Count)"
Write-Host "Pending: $($PendingKeywords.Count)"

if ($PendingKeywords.Count -eq 0) {
    Write-Host "All keywords already crawled." -ForegroundColor Green
    exit 0
}

foreach ($kw in $PendingKeywords) {
    $kw = $kw.Trim()
    if ($kw -eq "") { continue }

    Write-Host ""
    Write-Host ">>> Crawling keyword: '$kw'"
    $cmd = "python main.py --platform xhs --lt qrcode --type search --keywords `"$kw`""

    try {
        Invoke-Expression $cmd
        Add-Content -Path $CompletedFile -Value $kw
        Write-Host "SUCCESS: $kw" -ForegroundColor Green

        if ($DelaySeconds -gt 0) {
            Write-Host "Waiting $DelaySeconds seconds before next..."
            Start-Sleep -Seconds $DelaySeconds
        }
    }
    catch {
        Write-Host "FAILED: $kw - $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Batch crawling finished!" -ForegroundColor Cyan
Write-Host "Data saved in ./data/xhs/"
Write-Host "Completed list: $CompletedFile"