@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║                                                          ║
echo  ║          [cyan]ZAPRET SERVICE UNINSTALLER[/cyan]                ║
echo  ║                                                          ║
echo  ╚══════════════════════════════════════════════════════════╝
echo.

:: Check admin rights
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [yellow]Requesting administrator privileges...[/yellow]
    powershell -NoProfile -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

echo [cyan]Removing Zapret service...[/cyan]
echo.

:: Stop and remove zapret service
sc query zapret >nul 2>&1
if %errorLevel%==0 (
    echo [cyan]Stopping zapret service...[/cyan]
    net stop zapret >nul 2>&1
    sc delete zapret >nul 2>&1
    echo [green]✓ zapret service removed[/green]
)

:: Kill winws process
tasklist /FI "IMAGENAME eq winws.exe" | find /I "winws.exe" > nul
if %errorLevel%==0 (
    echo [cyan]Stopping winws.exe process...[/cyan]
    taskkill /IM winws.exe /F > nul 2>&1
    echo [green]✓ winws.exe process terminated[/green]
)

:: Stop and remove WinDivert services
sc query WinDivert >nul 2>&1
if %errorLevel%==0 (
    echo [cyan]Stopping WinDivert service...[/cyan]
    net stop WinDivert >nul 2>&1
    sc delete WinDivert >nul 2>&1
    echo [green]✓ WinDivert service removed[/green]
)

sc query WinDivert14 >nul 2>&1
if %errorLevel%==0 (
    echo [cyan]Stopping WinDivert14 service...[/cyan]
    net stop WinDivert14 >nul 2>&1
    sc delete WinDivert14 >nul 2>&1
    echo [green]✓ WinDivert14 service removed[/green]
)

:: Remove utility files
if exist "%~dp0utils\game_filter.enabled" (
    del /f /q "%~dp0utils\game_filter.enabled"
)

if exist "%~dp0utils\check_updates.enabled" (
    del /f /q "%~dp0utils\check_updates.enabled"
)

echo.
echo [green]✓ Uninstallation complete![/green]
echo.
echo All Zapret services and processes have been removed.
echo.

pause