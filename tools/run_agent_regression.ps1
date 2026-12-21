param([switch]$SkipPanel)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py)) {
    $py = "python"
}

& $py -m py_compile app\main.py app\panel.py app\secscan.py app\secscan_workers.py tools\test_agent_bridge.py tools\test_agent_chat_flow.py tools\test_cloud_payload.py tools\test_agent_cloud_payload.py tools\test_kb_cloud_gate.py tools\test_memory_scope.py tools\test_memory_tiers.py tools\test_panel_scroll.py tools\test_secscan_import.py

& $py tools\test_agent_bridge.py
& $py tools\test_secscan_import.py
& $py tools\test_agent_chat_flow.py
& $py tools\test_cloud_payload.py
& $py tools\test_agent_cloud_payload.py
& $py tools\test_kb_cloud_gate.py
& $py tools\test_memory_scope.py
& $py tools\test_memory_tiers.py

if (-not $SkipPanel) {
    $old = $env:QT_QPA_PLATFORM
    $env:QT_QPA_PLATFORM = "offscreen"
    try {
        & $py tools\test_panel_scroll.py
    } finally {
        $env:QT_QPA_PLATFORM = $old
    }
}

Write-Output "agent_regression_ok"
