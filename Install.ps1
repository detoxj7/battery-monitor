$ErrorActionPreference = 'Stop'

$appName = "Battery Monitor"
$exeName = "Battery Monitor.exe"
$installDir = "$env:LOCALAPPDATA\Programs\$appName"
$shortcutDir = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\$appName"
$desktopDir = [Environment]::GetFolderPath("Desktop")

Write-Host "Installing $appName..." -ForegroundColor Cyan

# 1. Create Installation Directory
if (!(Test-Path $installDir)) {
    New-Item -ItemType Directory -Force -Path $installDir | Out-Null
}

# 2. Copy the executable
$sourceExe = Join-Path $PSScriptRoot "dist\$exeName"
if (!(Test-Path $sourceExe)) {
    Write-Host "Error: Cannot find $sourceExe. Please ensure the app was compiled first." -ForegroundColor Red
    Pause
    exit
}
Copy-Item -Path $sourceExe -Destination $installDir -Force
Write-Host "Copied executable to $installDir" -ForegroundColor Green

# 3. Create Start Menu Shortcut
if (!(Test-Path $shortcutDir)) {
    New-Item -ItemType Directory -Force -Path $shortcutDir | Out-Null
}
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$shortcutDir\$appName.lnk")
$Shortcut.TargetPath = "$installDir\$exeName"
$Shortcut.WorkingDirectory = $installDir
$Shortcut.Save()
Write-Host "Created Start Menu shortcut." -ForegroundColor Green

# 4. Create Desktop Shortcut
$DesktopShortcut = $WshShell.CreateShortcut("$desktopDir\$appName.lnk")
$DesktopShortcut.TargetPath = "$installDir\$exeName"
$DesktopShortcut.WorkingDirectory = $installDir
$DesktopShortcut.Save()
Write-Host "Created Desktop shortcut." -ForegroundColor Green

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "You can now launch '$appName' from your Desktop or Start Menu." -ForegroundColor White
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Pause
