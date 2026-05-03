@echo off
:: Auto-request admin privileges and launch the manager
>nul 2>&1 net session
if %errorLevel% neq 0 (
    powershell -Command "Start-Process '%~dp0zapret-manager.exe' -Verb runAs"
    exit /b
)
"%~dp0zapret-manager.exe"
