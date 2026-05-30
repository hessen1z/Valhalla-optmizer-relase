@echo off
setlocal EnableExtensions EnableDelayedExpansion

color 03
title VALHALLA - DirectX Shader Cache Cleaner

echo ==========================================
echo   VALHALLA - DirectX Shader Cache Cleaner
echo ==========================================
echo.

echo [1/3] Stopping DirectX Shader Cache service...
sc stop "DXGKrnl" >nul 2>&1

echo [2/3] Cleaning DirectX Shader Cache...
set "DS_PATH=%LOCALAPPDATA%\D3DSCache"
if exist "%DS_PATH%" (
    rd /s /q "%DS_PATH%" >nul 2>&1
    md "%DS_PATH%" >nul 2>&1
    echo       D3DSCache cleared: %DS_PATH%
) else (
    echo       D3DSCache folder not found, skipping.
)

echo [3/3] Cleaning GPU shader caches...
set "AMD_PATH=%LOCALAPPDATA%\AMD\DxCache"
set "NVIDIA_PATH=%LOCALAPPDATA%\NVIDIA\DXCache"
set "NVIDIA_GLCache=%LOCALAPPDATA%\NVIDIA\GLCache"

if exist "%AMD_PATH%" (
    rd /s /q "%AMD_PATH%" >nul 2>&1
    echo       AMD DxCache cleared.
)
if exist "%NVIDIA_PATH%" (
    rd /s /q "%NVIDIA_PATH%" >nul 2>&1
    echo       NVIDIA DXCache cleared.
)
if exist "%NVIDIA_GLCache%" (
    rd /s /q "%NVIDIA_GLCache%" >nul 2>&1
    echo       NVIDIA GLCache cleared.
)

echo.
echo [OK] DirectX Shader Cache cleaned!
echo Restart recommended for full effect.
pause
exit /b 0