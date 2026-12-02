# Build the WhaleGirl 3D base prototype with the portable w64devkit + SDL3 SDK.
# No system PATH changes, no Visual Studio, no CMake.
param(
    [string]$DevkitRoot = '',
    [string]$SdlBase = '',
    [string]$OutFile = ''
)
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$devkitRoot = if ($DevkitRoot) { (Resolve-Path -LiteralPath $DevkitRoot).Path } else { Join-Path $root '.toolchains\w64devkit' }
$gxx = Get-ChildItem -LiteralPath $devkitRoot -Filter 'g++.exe' -Recurse -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $gxx) {
    throw "g++.exe not found under $devkitRoot. Run setup-toolchain.ps1 first."
}

$sdlBase = if ($SdlBase) { (Resolve-Path -LiteralPath $SdlBase).Path } else { Join-Path $root '.toolchains\SDL3' }
$sdlRoot = Get-ChildItem -LiteralPath $sdlBase -Directory -Filter 'SDL3-*' |
    Select-Object -First 1
if (-not $sdlRoot) {
    throw "SDL3 SDK not found under $sdlBase."
}
$sdlInclude = Join-Path $sdlRoot.FullName 'x86_64-w64-mingw32\include'
$sdlLib = Join-Path $sdlRoot.FullName 'x86_64-w64-mingw32\lib'
$sdlBin = Join-Path $sdlRoot.FullName 'x86_64-w64-mingw32\bin'

$out = if ($OutFile) { $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutFile) } else { Join-Path $PSScriptRoot 'whale3d.exe' }
$windres = Get-ChildItem -LiteralPath $devkitRoot -Filter 'windres.exe' -Recurse -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $windres) {
    throw "windres.exe not found under $devkitRoot."
}
$resourceObj = Join-Path $PSScriptRoot 'whale3d.res.o'
& $windres.FullName -O coff -o $resourceObj (Join-Path $PSScriptRoot 'whale3d.rc')
if ($LASTEXITCODE -ne 0) { throw "windres failed with exit code $LASTEXITCODE" }
$ozzSrc = Join-Path $PSScriptRoot 'third_party\ozz-animation-master'
# Step 11: the runtime no longer links ozz. Skeleton, clips, sampling and
# local-to-model all come from core/skeleton.h, so the three archives and the
# include path below are gone from the command line on purpose. The sources are
# left in third_party for reference (and for the step 9 measurements).
if (-not (Test-Path -LiteralPath $ozzSrc)) {
    Write-Host "note: third_party/ozz-animation-master is absent; the build no longer needs it"
}
$engineInclude = Join-Path $root 'vendor\wg3d\include'
$engineLib = Join-Path $root 'vendor\wg3d\lib\libwg3d.dll.a'
$engineDll = Join-Path $root 'vendor\wg3d\bin\wg3d.dll'
if (-not (Test-Path -LiteralPath $engineInclude)) {
    throw "engine SDK headers not found: $engineInclude"
}
if (-not (Test-Path -LiteralPath $engineLib)) {
    throw "engine import library not found: $engineLib"
}
if (-not (Test-Path -LiteralPath $engineDll)) {
    throw "engine runtime DLL not found: $engineDll"
}
$sources = @(
    (Join-Path $PSScriptRoot 'main.cpp'),
(Join-Path $PSScriptRoot 'pet_shell.cpp'),
    (Join-Path $PSScriptRoot 'shell_ui.cpp'),
    (Join-Path $PSScriptRoot 'emotion_bus.cpp'),
    (Join-Path $PSScriptRoot 'sprite.cpp'),
    (Join-Path $PSScriptRoot 'sprite_manifest.cpp'),
    (Join-Path $PSScriptRoot 'content_manifest.cpp'),
    (Join-Path $PSScriptRoot 'inspect_overlay.cpp'),
    $resourceObj
)
& $gxx.FullName -std=c++17 -Os -s -Wall -Wextra -mwindows `
    -ffunction-sections -fdata-sections `
    "-ffile-prefix-map=$root=." `
    "-ffile-prefix-map=$devkitRoot=toolchains/w64devkit" `
    "-ffile-prefix-map=$($sdlRoot.FullName)=toolchains/SDL3" `
    "-I$PSScriptRoot" "-I$engineInclude" "-I$sdlInclude" `
    $sources `
    $engineLib `
    "-L$sdlLib" `
    -lSDL3 `
    -lopengl32 -lgdi32 -luser32 -lshell32 -ladvapi32 -lws2_32 -lpsapi -lbcrypt -lcabinet `
    -static-libgcc -static-libstdc++ `
    "-Wl,--gc-sections" `
    -o $out
if ($LASTEXITCODE -ne 0) { throw "g++ failed with exit code $LASTEXITCODE" }

Copy-Item -LiteralPath (Join-Path $sdlBin 'SDL3.dll') -Destination (Join-Path $PSScriptRoot 'SDL3.dll') -Force

# The engine is a private DLL: the public tree only carries this runtime and
# the import library, never the engine implementation.
$outDir = Split-Path -Parent $out
Copy-Item -LiteralPath $engineDll -Destination (Join-Path $outDir 'wg3d.dll') -Force
Copy-Item -LiteralPath $engineDll -Destination (Join-Path $PSScriptRoot 'wg3d.dll') -Force

Get-Item -LiteralPath $out, (Join-Path $PSScriptRoot 'SDL3.dll'), (Join-Path $PSScriptRoot 'wg3d.dll') |
    Select-Object Name, @{n='MB';e={[math]::Round($_.Length / 1MB, 2)}}, Length |
    Format-Table -AutoSize

Write-Host "Build OK: $out"
