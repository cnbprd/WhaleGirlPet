param(
    [string]$BaseRepo = "F:\whale3d\WhaleGirl3DEngine",
    [string]$PatchDir = $PSScriptRoot
)
$ErrorActionPreference = "Stop"
$patches = @(
    "v248-shell-wave-endbone.patch",
    "v251-shell-pat-fingers.patch",
    "v254-shell-wave-trace-names.patch",
    "v255-shell-ik-probe-bip-chains.patch",
    "v262-shell-wave-weight-once.patch",
    "v263-shell-pat-target-near-head.patch",
    "v270-shell-head-click-fallback.patch"
)
$cumulative = "whale3d-shell-v248-v270-cumulative.patch"
$expected = @{
    "v270-shell-head-click-fallback.patch" = "ade08f181a223f1c4a18ab8ab11af84fbb73a9cd6bc17a192f5d92deedaf5cc7"
    "whale3d-shell-v248-v270-cumulative.patch" = "543a13851844ef350966041ead1ae50cb2bbe2a0f0d0715784cfb66f28b7d4d2"
    "RESULT" = "88CA5F9A4330910C1BA36020070A444E438D681C9F4740768C9156B1B02B7396"
}
$ok = $true
Write-Host "[1/5] patch file hashes"
foreach ($p in ($patches + $cumulative)) {
    $full = Join-Path $PatchDir $p
    if (-not (Test-Path -LiteralPath $full)) { Write-Host "MISSING $p"; $ok = $false; continue }
    $item = Get-Item -LiteralPath $full
    $h = (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLowerInvariant()
    Write-Host ("  {0}  {1} B  {2}" -f $p, $item.Length, $h)
    if ($expected.ContainsKey($p) -and $h -ne $expected[$p]) { Write-Host "  HASH MISMATCH $p"; $ok = $false }
}
$root = Join-Path ([IO.Path]::GetTempPath()) ("whale3d_patch_verify_" + [Guid]::NewGuid().ToString("N").Substring(0,8))
$dirCum = Join-Path $root "cumulative"
$dirSeq = Join-Path $root "sequential"
foreach ($d in @($dirCum, $dirSeq)) {
    New-Item -ItemType Directory -Path (Join-Path $d "hosts\win-shell") -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $BaseRepo "hosts\win-shell\main.cpp") -Destination (Join-Path $d "hosts\win-shell\main.cpp") -Force
    & git -C $d init -q
}
Write-Host "[2/5] cumulative apply"
& git -C $dirCum apply --check (Join-Path $PatchDir $cumulative)
if ($LASTEXITCODE -ne 0) { $ok = $false }
& git -C $dirCum apply (Join-Path $PatchDir $cumulative)
if ($LASTEXITCODE -ne 0) { $ok = $false; Write-Host "  cumulative apply failed rc=$LASTEXITCODE" } else { Write-Host "  rc=0" }
Write-Host "[3/5] sequential apply"
foreach ($p in $patches) {
    & git -C $dirSeq apply --check (Join-Path $PatchDir $p)
    if ($LASTEXITCODE -ne 0) { $ok = $false; Write-Host "  check failed: $p rc=$LASTEXITCODE"; continue }
    & git -C $dirSeq apply (Join-Path $PatchDir $p)
    if ($LASTEXITCODE -ne 0) { $ok = $false; Write-Host "  apply failed: $p rc=$LASTEXITCODE" } else { Write-Host "  ok $p" }
}
Write-Host "[4/5] result comparison"
$hCum = (Get-FileHash -LiteralPath (Join-Path $dirCum "hosts\win-shell\main.cpp") -Algorithm SHA256).Hash
$hSeq = (Get-FileHash -LiteralPath (Join-Path $dirSeq "hosts\win-shell\main.cpp") -Algorithm SHA256).Hash
Write-Host "  cumulative=$hCum"
Write-Host "  sequential=$hSeq"
Write-Host "  identical=$($hCum -eq $hSeq)"
if ($hCum -ne $hSeq -or $hCum -ne $expected["RESULT"]) { $ok = $false; Write-Host "  RESULT HASH MISMATCH" }
Write-Host "[5/5] read-only private repo check"
$dirty = & git -C $BaseRepo status --porcelain -- hosts/win-shell/main.cpp
Write-Host "  private main.cpp dirty=[$dirty]"
if ($dirty) { $ok = $false }
& git -C $BaseRepo apply --check (Join-Path $PatchDir $cumulative)
Write-Host "  private apply --check rc=$LASTEXITCODE"
if ($LASTEXITCODE -ne 0) { $ok = $false }
Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
if ($ok) { Write-Host "VERIFY OK"; exit 0 } else { Write-Host "VERIFY FAILED"; exit 1 }
