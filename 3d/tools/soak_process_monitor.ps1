param(
  [Parameter(Mandatory=$true)][int]$AppPid,
  [int]$RunnerPid = 0,
  [Parameter(Mandatory=$true)][string]$Tag,
  [int]$IntervalSeconds = 30
)
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$log = Join-Path $root "3d\longrun_$Tag.monitor.log"
function Write-Monitor([string]$line) {
  Add-Content -LiteralPath $log -Value ("{0} {1}" -f (Get-Date -Format "yyyy-MM-ddTHH:mm:ssK"), $line) -Encoding utf8
}
Write-Monitor "monitor_start app_pid=$AppPid runner_pid=$RunnerPid interval=${IntervalSeconds}s"
while ($true) {
  $app = Get-Process -Id $AppPid -ErrorAction SilentlyContinue
  if (-not $app) {
    Write-Monitor "app_gone pid=$AppPid"
    break
  }
  $runner = if ($RunnerPid -gt 0) { Get-Process -Id $RunnerPid -ErrorAction SilentlyContinue } else { $null }
  $rss = [math]::Round($app.WorkingSet64 / 1MB, 1)
  $cpu = if ($null -ne $app.CPU) { [math]::Round($app.CPU, 1) } else { 0 }
  if ($RunnerPid -gt 0 -and -not $runner) {
    Write-Monitor "runner_gone app_pid=$AppPid rss_mb=$rss"
    break
  }
  Write-Monitor "alive app_pid=$AppPid rss_mb=$rss cpu_s=$cpu runner_alive=$([bool]$runner)"
  Start-Sleep -Seconds $IntervalSeconds
}
