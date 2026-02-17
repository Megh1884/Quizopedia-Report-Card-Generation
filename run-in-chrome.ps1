# Quizopedia - Run backend and open app in Chrome (not in Cursor browser)
# Usage: Right-click -> Run with PowerShell, or in terminal: .\run-in-chrome.ps1

$backendPath = Join-Path $PSScriptRoot "backend"
$url = "http://127.0.0.1:8000/"

# Start Django server in a new window (so you can see logs and stop with Ctrl+C)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; .\venv\Scripts\Activate.ps1; python manage.py runserver"

# Wait for server to be ready
Start-Sleep -Seconds 4

# Open Chrome
$chromePaths = @(
    "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)
$opened = $false
foreach ($p in $chromePaths) {
    if (Test-Path $p) {
        Start-Process $p $url
        $opened = $true
        break
    }
}
if (-not $opened) {
    Start-Process $url
}

Write-Host "Quizopedia opened in your browser."
Write-Host "Login: student1 / student123 (student) or admin / admin123 (admin)."
Write-Host "Server is running in the other window. Close that window to stop the server."
