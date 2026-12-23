# Creates (or replaces) the Windows task "ESW afternoon" for the current user: 2:32 PM, Monday to Friday. No administrator rights, no
# stored password. The task "ESW forward log" (11:30 PM and 7:15 AM) is not changed. To remove: Unregister-ScheduledTask 'ESW afternoon'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\pythonw.exe'
if (-not (Test-Path $python)) { throw "not found: $python" }
$action = New-ScheduledTaskAction -Execute $python -Argument '"scripts\afternoon_log.py"' -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At '14:32'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
$who = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'ESW afternoon' -Action $action -Trigger $trigger -Settings $settings -Principal $who `
    -Description 'Writes the afternoon ETF signal and pushes it (docs/operations/AFTERNOON.md).' -Force | Out-Null
Get-ScheduledTask -TaskName 'ESW afternoon' | Get-ScheduledTaskInfo | Select-Object TaskName, NextRunTime
