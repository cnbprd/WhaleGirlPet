param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$Only = '',
    [switch]$ValidateOnly
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$iscc = Join-Path $repo 'tools\inno\ISCC.exe'
$iss = Join-Path $repo 'installer\whale3d.iss'
$payloadRoot = Join-Path $repo 'build\3d-installer-payload'
$outDir = Join-Path $repo 'dist\3d'

if (-not (Test-Path -LiteralPath $iscc)) { throw "Inno Setup compiler not found: $iscc" }
if (-not (Test-Path -LiteralPath $iss)) { throw "Installer script not found: $iss" }

function Get-ZipWgmInfo {
    param(
        [Parameter(Mandatory = $true)][string]$ZipPath,
        [Parameter(Mandatory = $true)][string]$Label,
        [string[]]$Names = @('assets/models/whale_girl.wgm'),
        [string[]]$Sidecars = @()
    )
    $zip = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
    try {
        $found = @()
        foreach ($name in $Names) {
            $entries = @($zip.Entries | Where-Object {
                $_.FullName -eq $name
            })
            if ($entries.Count -ne 1) {
                throw "$Label zip must contain exactly one $name (found $($entries.Count))"
            }
            $entry = $entries[0]
            if ($entry.Length -lt 1MB) {
                throw "$Label WGM too small: $name is $($entry.Length) bytes (need >= 1 MiB)"
            }

            $magicStream = $entry.Open()
            try {
                $reader = New-Object System.IO.BinaryReader($magicStream)
                $magicBytes = $reader.ReadBytes(4)
            } finally {
                if ($reader) { $reader.Dispose() } else { $magicStream.Dispose() }
            }
            if ($magicBytes.Length -ne 4) { throw "$Label WGM magic tail is incomplete: $name" }
            $magic = [System.Text.Encoding]::ASCII.GetString($magicBytes)
            if ($magic -ne 'WGM1') { throw "$Label WGM magic is '$magic', expected 'WGM1': $name" }

            $hashStream = $entry.Open()
            try {
                $sha = [System.Security.Cryptography.SHA256]::Create()
                try {
                    $hash = ([BitConverter]::ToString($sha.ComputeHash($hashStream)) -replace '-', '').ToLowerInvariant()
                } finally { $sha.Dispose() }
            } finally { $hashStream.Dispose() }

            $found += [pscustomobject]@{
                Path = $name
                Bytes = $entry.Length
                Magic = $magic
                SHA256 = $hash
            }
        }
        foreach ($name in $Sidecars) {
            $entries = @($zip.Entries | Where-Object {
                $_.FullName -eq $name
            })
            if ($entries.Count -ne 1) {
                throw "$Label zip must contain exactly one $name (found $($entries.Count))"
            }
            if ($entries[0].Length -lt 1) {
                throw "$Label sidecar is empty: $name"
            }
        }
        return $found
    } finally {
        $zip.Dispose()
    }
}

$packages = @(
    @{ Version = '3.4.3'; Zip = 'dist\3d\whale3d-maid-v218-dev.zip'; Suffix = '-maid-v218'; PayloadKey = '3.4.3-maid-v218'; WgmGate = $true },
    @{ Version = '3.4.3'; Zip = 'dist\3d\whale3d-maid-v218-dev.zip'; Suffix = '-maid-v218-dev'; PayloadKey = '3.4.3-maid-v218-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV218'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v205-dev.zip'; Suffix = '-maid-v205-dev'; PayloadKey = '3.4.2-maid-v205-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV205'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v145-dev.zip'; Suffix = '-maid-v145-dev'; PayloadKey = '3.4.2-maid-v145-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV145'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v142-dev.zip'; Suffix = '-maid-v142-dev'; PayloadKey = '3.4.2-maid-v142-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV142'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v137-dev.zip'; Suffix = '-maid-v137-dev'; PayloadKey = '3.4.2-maid-v137-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV137'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v135-dev.zip'; Suffix = '-maid-v135-dev'; PayloadKey = '3.4.2-maid-v135-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV135'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v134-dev.zip'; Suffix = '-maid-v134-dev'; PayloadKey = '3.4.2-maid-v134-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV134'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v133-dev.zip'; Suffix = '-maid-v133-dev'; PayloadKey = '3.4.2-maid-v133-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV133'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v132-dev.zip'; Suffix = '-maid-v132-dev'; PayloadKey = '3.4.2-maid-v132-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV132'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v131-dev.zip'; Suffix = '-maid-v131-dev'; PayloadKey = '3.4.2-maid-v131-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV131'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v130-dev.zip'; Suffix = '-maid-v130-dev'; PayloadKey = '3.4.2-maid-v130-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV130'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v129-dev.zip'; Suffix = '-maid-v129-dev'; PayloadKey = '3.4.2-maid-v129-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV129'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v128-dev.zip'; Suffix = '-maid-v128-dev'; PayloadKey = '3.4.2-maid-v128-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV128'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-maid-v126-dev.zip'; Suffix = '-maid-v126-dev'; PayloadKey = '3.4.2-maid-v126-dev'; AppId = 'WhaleGirlPet3D-Test-MaidV126'; WgmGate = $true },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-whale-girl-v3.4.2-28bb-dev.zip'; Suffix = '-28bb-dev'; PayloadKey = '3.4.2-28bb-dev'; AppId = 'WhaleGirlPet3D-Test-28bb'; WgmGate = 'v47' },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-whale-girl-v3.4.2-28cg-dev.zip'; Suffix = '-28cg-dev'; PayloadKey = '3.4.2-28cg-dev'; AppId = 'WhaleGirlPet3D-Test-28cg'; WgmGate = 'v47cg' },
    @{ Version = '3.4.2'; Zip = 'dist\3d\whale3d-whale-girl-v3.4.2-28cj-dev.zip'; Suffix = '-28cj-dev'; PayloadKey = '3.4.2-28cj-dev'; AppId = 'WhaleGirlPet3D-Test-28cj'; WgmGate = 'v47cj' },
    @{ Version = '3.4.0'; Zip = 'dist\3d\whale3d-whale-girl-v3.4-realistic-dev.zip'; Suffix = '-realistic-dev'; PayloadKey = '3.4.0-realistic-dev'; AppId = 'WhaleGirlPet3D-Test-Realistic'; WgmGate = $true },
    @{ Version = '3.3.0'; Zip = '3d\whale3d-whale-girl-v3.3-dual-dev.zip'; Suffix = '-dual-dev'; PayloadKey = '3.3.0-dual-dev'; AppId = 'WhaleGirlPet3D-Test-Dual'; WgmGate = 'dual' },
    @{ Version = '3.3.0'; Zip = '3d\whale3d-whale-girl-v3.3-dual-expr-dev.zip'; Suffix = '-dual-expr-dev'; PayloadKey = '3.3.0-dual-expr-dev'; AppId = 'WhaleGirlPet3D-Test-Dual-Expr'; WgmGate = 'dual' },
    @{ Version = '3.3.0'; Zip = '3d\whale3d-whale-girl-v3.3-observe.zip'; Suffix = '-observe'; PayloadKey = '3.3.0-observe'; AppId = 'WhaleGirlPet3D-Test-Observe'; WgmGate = $true },
    @{ Version = '3.3.0'; Zip = '3d\whale3d-whale-girl-v3.3-negface-dev.zip'; Suffix = '-negface-dev'; PayloadKey = '3.3.0-negface-dev'; AppId = 'WhaleGirlPet3D-Test-Negface' },
    @{ Version = '3.2.0'; Zip = '3d\whale3d-whale-girl-v3.2-sprite.zip'; Suffix = '-sprite'; PayloadKey = '3.2.0-sprite' },
    @{ Version = '3.2.0'; Zip = '3d\whale3d-whale-girl-v3.2-dev.zip'; Suffix = '-dev'; PayloadKey = '3.2.0-dev' },
    @{ Version = '3.1.2'; Zip = '3d\whale3d-whale-girl-v3.zip' },
    @{ Version = '3.1.0'; Zip = '3d\whale3d-whale-girl-v2.zip' },
    @{ Version = '3.0.28'; Zip = '3d\whale3d-whale-girl-v1.zip' }
)

if ($Only) {
    $packages = $packages | Where-Object { "$($_.Version)$($_.Suffix)" -eq $Only }
    if (-not $packages) { throw "No package matched -Only '$Only'" }
}

New-Item -ItemType Directory -Path $outDir -Force | Out-Null
if (-not $ValidateOnly) {
    if (Test-Path -LiteralPath $payloadRoot) { Remove-Item -LiteralPath $payloadRoot -Recurse -Force }
    New-Item -ItemType Directory -Path $payloadRoot -Force | Out-Null
}

$results = @()
foreach ($pkg in $packages) {
    $zip = Join-Path $repo $pkg.Zip
    if (-not (Test-Path -LiteralPath $zip)) { throw "Package not found: $zip" }

    $wgm = $null
    if ($pkg.WgmGate) {
        $wgmNames = if ("$($pkg.WgmGate)" -eq 'dual') {
            @('assets/models/whale_girl.wgm', 'assets/models/whale_girl_chibi.wgm')
        } elseif ("$($pkg.WgmGate)" -eq 'v47' -or "$($pkg.WgmGate)" -eq 'v47cg' -or "$($pkg.WgmGate)" -eq 'v47cj') {
            @('assets/models/whale_girl.wgm', 'assets/models/whale_girl_chibi_v47.wgm')
        } else {
            @('assets/models/whale_girl.wgm')
        }
        $sidecars = if ("$($pkg.WgmGate)" -eq 'v47') {
            @('assets/models/v47_eyeline28bb_fullbody.tex0.msz', 'assets/models/v47_eyeline28bb_fullbody.tex1.msz')
        } elseif ("$($pkg.WgmGate)" -eq 'v47cg') {
            @('assets/models/v47_eyeline28cg_fullbody.tex0.msz', 'assets/models/whale_girl_chibi_v47.tex0.msz')
        } elseif ("$($pkg.WgmGate)" -eq 'v47cj') {
            @('assets/models/v47_eyeline28cj_fullbody.tex0.msz', 'assets/models/whale_girl_chibi_v47.tex0.msz')
        } else {
            @()
        }
        $wgm = @(Get-ZipWgmInfo -ZipPath $zip -Label "$($pkg.Version)$($pkg.Suffix)" -Names $wgmNames -Sidecars $sidecars)
        foreach ($item in $wgm) {
            Write-Host ("WGM gate {0}: {1} bytes, magic {2}, SHA256 {3}" -f `
                "$($pkg.Version)$($pkg.Suffix)/$([IO.Path]::GetFileName($item.Path))", $item.Bytes, $item.Magic, $item.SHA256)
        }
    }

    if ($ValidateOnly) {
        $results += [pscustomobject]@{
            Version = $pkg.Version
            Setup = '(validate only)'
            Bytes = if ($wgm) { $wgm[0].Bytes } else { 0 }
            SHA256 = if ($wgm) { $wgm[0].SHA256 } else { '' }
            Wgms = if ($wgm) { ($wgm | ForEach-Object { "$([IO.Path]::GetFileName($_.Path))=$($_.Bytes)" }) -join '; ' } else { '' }
        }
        continue
    }

    $payloadKey = if ($pkg.PayloadKey) { $pkg.PayloadKey } else { $pkg.Version }
    $payload = Join-Path $payloadRoot $payloadKey
    New-Item -ItemType Directory -Path $payload -Force | Out-Null
    Expand-Archive -LiteralPath $zip -DestinationPath $payload -Force

    $isccArgs = @("/DAppVersion=$($pkg.Version)", "/DBuildSuffix=$($pkg.Suffix)", "/DPayloadDir=$payload")
    if ($pkg.AppId) { $isccArgs += "/DAppId=$($pkg.AppId)" }
    & $iscc @isccArgs $iss
    if ($LASTEXITCODE -ne 0) { throw "ISCC failed for $($pkg.Version)$($pkg.Suffix) (exit $LASTEXITCODE)" }

    $setup = Join-Path $outDir "WhaleGirlPet-Setup-$($pkg.Version)$($pkg.Suffix).exe"
    if (-not (Test-Path -LiteralPath $setup)) { throw "Setup output missing: $setup" }
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $setup).Hash.ToLowerInvariant()
    $shaFile = "$setup.sha256"
    Set-Content -LiteralPath $shaFile -Value "$hash  $([IO.Path]::GetFileName($setup))" -Encoding ascii
    $results += [pscustomobject]@{
        Version = $pkg.Version
        Setup = $setup
        Bytes = (Get-Item -LiteralPath $setup).Length
        SHA256 = $hash
        Wgms = if ($wgm) { ($wgm | ForEach-Object { "$([IO.Path]::GetFileName($_.Path))=$($_.Bytes)" }) -join '; ' } else { '' }
    }
}

$results | Format-Table -AutoSize
