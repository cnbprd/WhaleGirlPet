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
        [string[]]$Names = @('assets/models/whale_girl.wgm')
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
        return $found
    } finally {
        $zip.Dispose()
    }
}

function Get-ZipEntryInfo {
    param(
        [Parameter(Mandatory = $true)][string]$ZipPath,
        [Parameter(Mandatory = $true)][string]$Name
    )
    $zip = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
    try {
        $entries = @($zip.Entries | Where-Object { $_.FullName -eq $Name })
        if ($entries.Count -ne 1) {
            throw "zip must contain exactly one $Name (found $($entries.Count)): $ZipPath"
        }
        $entry = $entries[0]
        $stream = $entry.Open()
        try {
            $reader = New-Object System.IO.BinaryReader($stream)
            $data = $reader.ReadBytes([int]$entry.Length)
        } finally {
            if ($reader) { $reader.Dispose() } else { $stream.Dispose() }
        }
        $sha = [System.Security.Cryptography.SHA256]::Create()
        try {
            $hash = ([BitConverter]::ToString($sha.ComputeHash($data)) -replace '-', '').ToUpperInvariant()
        } finally { $sha.Dispose() }
        return [pscustomobject]@{
            Path = $Name
            Bytes = $data.Length
            SHA256 = $hash
            Data = $data
        }
    } finally {
        $zip.Dispose()
    }
}

function Assert-ToonPayload {
    param(
        [Parameter(Mandatory = $true)][string]$ZipPath,
        [Parameter(Mandatory = $true)][string]$Label,
        [Parameter(Mandatory = $true)][hashtable]$Expected
    )
    $info = @{}
    foreach ($name in $Expected.Keys) {
        $item = Get-ZipEntryInfo -ZipPath $ZipPath -Name $name
        if ($item.SHA256 -ne $Expected[$name].ToUpperInvariant()) {
            throw "$Label toon gate hash mismatch: $name is $($item.SHA256), expected $($Expected[$name])"
        }
        $info[$name] = $item
    }

    $passesJson = [System.Text.Encoding]::UTF8.GetString($info['assets/passes.json'].Data) | ConvertFrom-Json
    $outline = @($passesJson.passes | Where-Object {
        $_.name -eq 'outline' -and $_.vs -eq 'model.vert' -and $_.fs -eq 'outline.frag'
    })
    if ($outline.Count -ne 1) {
        throw "$Label passes.json must contain exactly one outline pass (model.vert + outline.frag)"
    }
    return $info
}

$packages = @(
    @{ Version = '3.3.1'; Zip = '3d\whale3d-whale-girl-v3.3.1-toon-dual.zip'; Suffix = '-toon-dual'; PayloadKey = '3.3.1-toon-dual'; AppId = 'WhaleGirlPet3D-Test-ToonDual'; WgmGate = 'dual'; ToonGate = @{
        'assets/shaders/model.vert' = 'CA235D0EB3A6BB298374376BA973DF90C74C139777DE0EFF3616556F3393ACE8'
        'assets/shaders/model.frag' = '240A25F404B69E51D9BAE65E7E8A523DFC9BA4E4C23870DA49EDC8FC07C9E8DA'
        'assets/shaders/outline.frag' = '9CD661371F82E9159394D490FCA17615A2E1882A2B125F043946F2588E7D4FFD'
        'assets/passes.json' = '482BB103560E87CFD3C43F8308348F9EFFFF8F19B4FBAF095C205142D0045D05'
    }; ContentGate = 'EA188E97293363A8630472328FEDB60F5BDC4234005C90707235D949BC274F7B' },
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
        } else {
            @('assets/models/whale_girl.wgm')
        }
        $wgm = @(Get-ZipWgmInfo -ZipPath $zip -Label "$($pkg.Version)$($pkg.Suffix)" -Names $wgmNames)
        foreach ($item in $wgm) {
            Write-Host ("WGM gate {0}: {1} bytes, magic {2}, SHA256 {3}" -f `
                "$($pkg.Version)$($pkg.Suffix)/$([IO.Path]::GetFileName($item.Path))", $item.Bytes, $item.Magic, $item.SHA256)
        }
    }

    $toon = $null
    if ($pkg.ToonGate) {
        $toon = Assert-ToonPayload -ZipPath $zip -Label "$($pkg.Version)$($pkg.Suffix)" -Expected $pkg.ToonGate
        foreach ($item in $toon.Values) {
            Write-Host ("Toon gate {0}/{1}: {2} bytes, SHA256 {3}" -f `
                "$($pkg.Version)$($pkg.Suffix)", $item.Path, $item.Bytes, $item.SHA256)
        }
    }

    $content = $null
    if ($pkg.ContentGate) {
        $content = Get-ZipEntryInfo -ZipPath $zip -Name 'content.json'
        if ($content.SHA256 -ne $pkg.ContentGate.ToUpperInvariant()) {
            throw "$($pkg.Version)$($pkg.Suffix) content gate hash mismatch: content.json is $($content.SHA256), expected $($pkg.ContentGate)"
        }
        Write-Host ("Content gate {0}/content.json: {1} bytes, SHA256 {2}" -f `
            "$($pkg.Version)$($pkg.Suffix)", $content.Bytes, $content.SHA256)
    }

    if ($ValidateOnly) {
        $results += [pscustomobject]@{
            Version = $pkg.Version
            Setup = '(validate only)'
            Bytes = if ($wgm) { $wgm[0].Bytes } else { 0 }
            SHA256 = if ($wgm) { $wgm[0].SHA256 } else { '' }
            Wgms = if ($wgm) { ($wgm | ForEach-Object { "$([IO.Path]::GetFileName($_.Path))=$($_.Bytes)" }) -join '; ' } else { '' }
            Toon = if ($toon) { 'outline=on' } else { '' }
            Content = if ($content) { 'verified' } else { '' }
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
        Toon = if ($toon) { 'outline=on' } else { '' }
        Content = if ($content) { 'verified' } else { '' }
    }
}

$results | Format-Table -AutoSize
