# Register / update a Windows Scheduled Task that runs refresh.py on an interval.
# Current-user context; no admin required.
# Usage:  powershell -NoProfile -File scripts\setup_task.ps1
#         powershell -NoProfile -File scripts\setup_task.ps1 -Hours 2
param(
    [int]$Hours = 2
)
$ErrorActionPreference = 'Stop'

$SkillDir = Split-Path -Parent $PSScriptRoot
$TaskName = 'RadarDashboardRefresh'

$pyCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pyCmd) {
    Write-Error 'python not found in PATH.'
    exit 1
}
$python = $pyCmd.Source
$script = Join-Path $SkillDir 'scripts\refresh.py'

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $SkillDir
$trigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddMinutes(1)) `
    -RepetitionInterval (New-TimeSpan -Hours $Hours)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger `
    -Settings $settings -Description "RadarDashboard auto refresh every $Hours hour(s)" -Force | Out-Null

Write-Host "[OK] Registered task '$TaskName' every $Hours hour(s)."
Write-Host "  Run: $python `"$script`""
Write-Host "  Test now: Start-ScheduledTask -TaskName $TaskName"
Write-Host "  Remove: powershell -NoProfile -File scripts\remove_task.ps1"
