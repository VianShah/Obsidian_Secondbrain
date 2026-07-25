# Resolve paths relative to this script's location
$syncDir = $PSScriptRoot
$scriptDir = Split-Path -Path $syncDir -Parent

# Task 1: Daily Brief
$action1 = New-ScheduledTaskAction -Execute "python.exe" -Argument "$syncDir\daily_brief.py" -WorkingDirectory $syncDir
$trigger1 = New-ScheduledTaskTrigger -Daily -At 7:00AM
$settings1 = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -Action $action1 -Trigger $trigger1 -Settings $settings1 -TaskName "Obsidian Daily Sync" -Description "Runs the daily brief sync for Predixion AI" -Force

# Task 2: Create Daily Standups
$action2 = New-ScheduledTaskAction -Execute "python.exe" -Argument "$scriptDir\create_daily_standups.py" -WorkingDirectory $scriptDir
$trigger2 = New-ScheduledTaskTrigger -Daily -At 7:00AM
Register-ScheduledTask -Action $action2 -Trigger $trigger2 -Settings $settings1 -TaskName "Obsidian Daily Standup Generator" -Description "Creates daily standup files for internal team" -Force

# Task 3: Inbox Watcher (Every 5 minutes)
$action3 = New-ScheduledTaskAction -Execute "python.exe" -Argument "$scriptDir\inbox_watcher.py" -WorkingDirectory $scriptDir
$trigger3 = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 3650)
Register-ScheduledTask -Action $action3 -Trigger $trigger3 -Settings $settings1 -TaskName "Obsidian Inbox Watcher" -Description "Processes Inbox files every 5 minutes" -Force

# Task 4: App Connectors — Slack + Gmail (Every 15 minutes)
$action4 = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-WindowStyle Hidden -Command python.exe ingest_slack.py; python.exe ingest_gmail.py" `
    -WorkingDirectory $syncDir
$trigger4 = New-ScheduledTaskTrigger -Once -At (Get-Date) `
    -RepetitionInterval (New-TimeSpan -Minutes 15) `
    -RepetitionDuration (New-TimeSpan -Days 3650)
Register-ScheduledTask -Action $action4 -Trigger $trigger4 `
    -Settings $settings1 `
    -TaskName "Obsidian App Connectors Sync" `
    -Description "Pulls Slack messages and Gmail emails into Obsidian every 15 min" -Force

Write-Host "All tasks registered successfully."
