# Register a daily Windows Scheduled Task to refresh Yao Lab literature at 08:30
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$FetcherPath = Join-Path $RepoRoot "scripts\fetcher.py"
$PythonExe = (Get-Command python).Source

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$FetcherPath`" --days 7" -WorkingDirectory $RepoRoot
$Trigger = New-ScheduledTaskTrigger -Daily -At 08:30
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "YaoLabDailyLiteratureFetch" `
  -Action $Action `
  -Trigger $Trigger `
  -Settings $Settings `
  -Description "Daily 08:30 fetch of PubMed and OpenAlex literature for YAO LAB (4 subgroups)." `
  -Force

Write-Host "Scheduled task 'YaoLabDailyLiteratureFetch' registered for 08:30 daily."
