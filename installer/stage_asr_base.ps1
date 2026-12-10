param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$src = Join-Path $repo 'runtime\models\asr\models--Systran--faster-whisper-base'
$dst = Join-Path $repo 'build\asr-base-payload'
$model = Join-Path $src 'snapshots\ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66\model.bin'
if (-not (Test-Path -LiteralPath $model)) { throw "base model.bin not found: $model" }
$size = (Get-Item -LiteralPath $model).Length
if ($size -lt 100MB) { throw "base model.bin too small: $size" }
if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Recurse -Force }
New-Item -ItemType Directory -Path $dst -Force | Out-Null
Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force
$total = (Get-ChildItem -LiteralPath $dst -Recurse -File | Measure-Object Length -Sum).Sum
Write-Output ("staged={0} bytes={1} model.bin={2}" -f $dst, $total, $size)
