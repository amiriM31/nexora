# NEXORA autopilot (run daily via Task Scheduler)
$ErrorActionPreference = 'Stop'
Set-Location "C:\NEXORA"
# Use your project venv python if available:
$py = ".\.venv\Scripts\python.exe"
if (!(Test-Path $py)) { $py = "python" }
& $py manage.py run_nexora_autopilot
