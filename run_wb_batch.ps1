param(
    [int]$MaxNotes = 5,
    [int]$DelaySeconds = 10
)

$KeywordFile = "wb_keywords.txt"
$LogDir = "logs"
$CompletedFile = "$LogDir\completed_wb_keywords.txt"

if (!(Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir | Out-Null
}

$CompletedKeywords = @()
if (Test-Path $CompletedFile) {
    $CompletedKeywords = Get-Content -Path $CompletedFile -Encoding UTF8  #  UTF8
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

# === 在循环外定义一次即可（效率更高）===
$WEIBO_COOKIE = "SCF=AvxVIAxcjnwr3bzVsat6SgeVXoY2tkJ7bCp-GIEcbZ-h4nyclvvJ8YxKOKVA6N2pgHPQwQYk4magbINO8-Hxqxo.; SINAGLOBAL=8596233374756.175.1761368940773; ULV=1763173506567:2:1:1:6320248983599.999.1763173506564:1761368940778; XSRF-TOKEN=qJAI3S49Obox8uuTEEUnBpDu; PC_TOKEN=b67f928d25; SUB=_2A25ERF3tDeRhGeFG71QY-SfEyzSIHXVnON8lrDV8PUNbmtAYLU_AkW9NeXsHh2l4SL0JF0_hR4Iw4vF___tfLA12; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WWiVeXB2zqlx-0LAwP.VQ2p5NHD95QN1hBc1K.41h5RWs4DqcjePciE9gHA9HvkPfvk; ALF=02_1768405693; WBPSESS=Dt2hbAUaXfkVprjyrAZT_OjxX9gaXcf5k-clCc6MZsTsqcfpVXMfXQH6g6iIO0e5e9mrVUchZF9Mb2f9NMRsxRpiuhe-szFlDNWgADox3xwJYnyhtGDfgstz5q4d7ujwj3o158EQ69xu2FeaaA0MAcEqOTXsrD9vuirAES57ivlZwQTk-wWZ5bGPNi6d4L2HbDAgXXkNdUA6TcojULuV_g=="

foreach ($kw in $PendingKeywords) {
    $kw = $kw.Trim()
    if ($kw -eq "") { continue }

    Write-Host ""
    Write-Host ">>> Crawling keyword: '$kw'"
    
    # ✅ 关键修复：传入 --cookies 参数
    $cmd = "python main.py --platform wb --lt cookie --cookies `"$WEIBO_COOKIE`" --type search --keywords `"$kw`""

    try {
        Invoke-Expression $cmd
        Add-Content -Path $CompletedFile -Value $kw -Encoding UTF8  #  UTF8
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
Write-Host "Data saved in ./data/wb/"  # 改为 wb
Write-Host "Completed list: $CompletedFile"