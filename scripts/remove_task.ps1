# Remove the Windows Scheduled Task registered by this skill.
# Usage: powershell -NoProfile -File scripts\remove_task.ps1
$TaskName = 'RadarDashboardRefresh'
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "[OK] Removed task '$TaskName'."
} else {
    Write-Host "Task '$TaskName' not found."
}
