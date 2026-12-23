# Creates (or replaces) the Windows task "ESW forward log" for the current user. No administrator rights, no stored password.
# Evening 11:30 PM Monday to Friday, morning 7:15 AM Monday to Saturday; a missed run is made up for when the laptop is on again.
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\pythonw.exe'
if (-not (Test-Path $python)) { throw "not found: $python" }
$week = 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'
$action = New-ScheduledTaskAction -Execute $python -Argument '"scripts\daily_log.py"' -WorkingDirectory $root
$triggers = @(
    (New-ScheduledTaskTrigger -Weekly -DaysOfWeek $week -At '23:30'),
    (New-ScheduledTaskTrigger -Weekly -DaysOfWeek ($week + 'Saturday') -At '07:15')
)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$who = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'ESW forward log' -Action $action -Trigger $triggers -Settings $settings -Principal $who `
    -Description 'Writes the daily ETF signals into the forward log and pushes it (docs/operations/DAILY_LOG.md).' -Force | Out-Null
Get-ScheduledTask -TaskName 'ESW forward log' | Get-ScheduledTaskInfo | Select-Object TaskName, NextRunTime
