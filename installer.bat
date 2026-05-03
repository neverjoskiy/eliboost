@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║                                                          ║
echo  ║          [cyan]ZAPRET SERVICE INSTALLER[/cyan]                  ║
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

echo [cyan]Installing Zapret Service Manager...[/cyan]
echo.

:: Check Python
where python >nul 2>&1
if %errorLevel% neq 0 (
    echo [red]Python not found. Please install Python 3.8+[/red]
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b
)

:: Check pip
python -m pip --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [yellow]Installing pip...[/yellow]
    python -m ensurepip --default-pip
)

:: Install rich
echo [cyan]Installing rich library...[/cyan]
python -m pip install rich --quiet
if %errorLevel% neq 0 (
    echo [yellow]Installing rich with upgrade...[/yellow]
    python -m pip install rich --upgrade --quiet
)

:: Create utils directory
if not exist "%~dp0utils\" (
    mkdir "%~dp0utils"
)

:: Create user list files
if not exist "%~dp0lists\list-general-user.txt" (
    echo domain.example.abc > "%~dp0lists\list-general-user.txt"
)

if not exist "%~dp0lists\ipset-exclude-user.txt" (
    echo 203.0.113.113/32 > "%~dp0lists\ipset-exclude-user.txt"
)

:: Check bin folder
if not exist "%~dp0bin\winws.exe" (
    echo [red]Error: bin\winws.exe not found![/red]
    echo Please extract the zapret archive first.
    pause
    exit /b
)

:: Create settings
if not exist "%~dp0.service\" (
    mkdir "%~dp0.service"
)

echo.
echo [green]✓ Installation complete![/green]
echo.
echo Run [yellow]main.py[/yellow] to start the service manager.
echo.

python "%~dp0main.py"

pause