@echo off
setlocal EnableExtensions EnableDelayedExpansion

color 06
title VALHALLA - Delivery Optimization Cleaner

echo ==========================================
echo   VALHALLA - Delivery Optimization Cache
echo ==========================================
echo.

echo [1/2] Stopping Delivery Optimization service...
net stop dosvc >nul 2>&1

echo [2/2] Cleaning Delivery Optimization cache...
rd /s /q "%SystemRoot%\SoftwareDistribution\DeliveryOptimization" >nul 2>&1
powershell -NoProfile -Command "Delete-DeliveryOptimizationCache -Force" >nul 2>&1

echo.
echo [OK] Delivery Optimization cache cleared!
echo Restart recommended.
pause
exit /b 0
