# Registry & Batch Tweaks Analysis Report

This report analyzes the reference tweaks and compares them against the current VALHALLA Optimizer codebase.
Total tweaks analyzed: 292

## 1. Tweaks Already in Optimizer
**Count: 23**
- `FOR /F %%a in ('WMIC PATH Win32_USBHub GET DeviceID^| FINDSTR /L "VID_"') DO (` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "EnhancedPowerManagementEnabled" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "AllowIdleIrpInD3" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "SelectiveSuspendOn" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "DeviceSelectiveSuspended" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "SelectiveSuspendEnabled" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `REG ADD "HKLM\SYSTEM\CurrentControlSet\Enum\%%a\Device Parameters" /F /V "IdleInWorkingState" /T REG_DWORD /d 0 >NUL 2>&1` (from Disable USB Idle.bat) found in: scripts\ethernet_usb_optimizer.bat, scripts\VAL_cleaner.bat
- `EnableTransparency` (from Regy.reg) found in: scripts\VAL_cleaner.bat, scripts\wifi_optimizer.bat
- `Value` (from Regy.reg) found in: scripts\VAL_cleaner.bat, scripts\wifi_optimizer.bat
- `HttpAcceptLanguageOptOut` (from Regy.reg) found in: scripts\VAL_cleaner.bat, scripts\wifi_optimizer.bat
- *...and 13 more.*

## 2. Missing Tweaks
**Count: 269**
- `SvcHostSplitThresholdInKB` (from 16GB Ram.reg)
- `SvcHostSplitThresholdInKB` (from 32GB Ram.reg)
- `SvcHostSplitThresholdInKB` (from 8GB Ram.reg)
- `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V` (from CLEAN1.bat)
- `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V` (from CLEAN2.bat)
- `ExitLatency` (from DPC-ISR lat.reg)
- `ExitLatencyCheckEnabled` (from DPC-ISR lat.reg)
- `Latency` (from DPC-ISR lat.reg)
- `LatencyToleranceDefault` (from DPC-ISR lat.reg)
- `LatencyToleranceFSVP` (from DPC-ISR lat.reg)
- *...and 259 more.*

## 3. Duplicated Tweaks
**Count: 5**
- `HKEY_LOCAL_MACHINE\SYSTEM\ControlSet001\Control::SvcHostSplitThresholdInKB` is repeated in: 16GB Ram.reg, 32GB Ram.reg, 8GB Ram.reg
- `::FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V` is repeated in: CLEAN1.bat, CLEAN2.bat
- `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\PriorityControl::Win32PrioritySeparation` is repeated in: LOWEST QU 24 hex.reg, Regy.reg
- `HKEY_CURRENT_USER\Control Panel\Desktop::Win8DpiScaling` is repeated in: Regy.reg, Responsiveness.reg
- `HKEY_CURRENT_USER\Control Panel\Desktop::DragFullWindows` is repeated in: Regy.reg, Responsiveness.reg

## 4. Conflicting Tweaks
- `HKEY_LOCAL_MACHINE\SYSTEM\ControlSet001\Control::SvcHostSplitThresholdInKB`:
  - Set to `dword:16777216` in 16GB Ram.reg
  - Set to `dword:33554432` in 32GB Ram.reg
  - Set to `dword:8388608` in 8GB Ram.reg
- `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\PriorityControl::Win32PrioritySeparation`:
  - Set to `dword:00000024` in LOWEST QU 24 hex.reg
  - Set to `dword:00000026` in Regy.reg

## 5. Unsafe / Outdated / Placebo
- `SvcHostSplitThresholdInKB` (from 16GB Ram.reg) - Windows 10+ handles SvcHost splitting based on RAM automatically.
- `SvcHostSplitThresholdInKB` (from 32GB Ram.reg) - Windows 10+ handles SvcHost splitting based on RAM automatically.
- `SvcHostSplitThresholdInKB` (from 8GB Ram.reg) - Windows 10+ handles SvcHost splitting based on RAM automatically.

## 6. Actually Useful (Latency/FPS/Responsiveness)
- `NetworkThrottlingIndex` (from Regy.reg)
- `SystemResponsiveness` (from Regy.reg)
- `OverlayTestMode` (from mpo_disable.reg)

## 7. Categorized (NVIDIA, Memory, Kernel, Scheduler)
**NVIDIA:** 14 tweaks
**Memory:** 7 tweaks
**Kernel:** 8 tweaks
**Scheduler:** 48 tweaks

## 8. Merging Recommendations
- Combine all UI/Animation disables (from `Regy.reg`) into a `UI_Optimization` module.
- Combine SvcHost threshold tweaks into a single script that detects RAM dynamically instead of 3 separate reg files.
- Combine all DPC/ISR graphics latency tolerance into a `Driver_Latency_Tuning` module.
- Combine `CLEAN1.bat` and `CLEAN2.bat` into a single `Temp_Cleanup` module.

## 9. Reversible vs Risky
**Risky:**
- `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V` (from CLEAN1.bat)
- `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V` (from CLEAN2.bat)
- `PriorityControl` (from Kernel.reg)
- `DisableOverlappedExecution` (from Kernel.reg)
- `TimeIncrement` (from Kernel.reg)
- `QuantumLength` (from Kernel.reg)
- `ExitLatency` (from DPC-ISR lat.reg)
- `ExitLatencyCheckEnabled` (from DPC-ISR lat.reg)
- `Latency` (from DPC-ISR lat.reg)
- `LatencyToleranceDefault` (from DPC-ISR lat.reg)
- `LatencyToleranceFSVP` (from DPC-ISR lat.reg)
- `LatencyTolerancePerfOverride` (from DPC-ISR lat.reg)
- `LatencyToleranceScreenOffIR` (from DPC-ISR lat.reg)
- `RtlCapabilityCheckLatency` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyActivelyUsed` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyIdleLongTime` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyIdleMonitorOff` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyIdleNoContext` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyIdleShortTime` (from DPC-ISR lat.reg)
- `DefaultD3TransitionLatencyIdleVeryLongTime` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceIdle0` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceIdle0MonitorOff` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceIdle1` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceIdle1MonitorOff` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceMemory` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceNoContext` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceNoContextMonitorOff` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceOther` (from DPC-ISR lat.reg)
- `DefaultLatencyToleranceTimerPeriod` (from DPC-ISR lat.reg)
- `DefaultMemoryRefreshLatencyToleranceActivelyUsed` (from DPC-ISR lat.reg)
- `DefaultMemoryRefreshLatencyToleranceMonitorOff` (from DPC-ISR lat.reg)
- `DefaultMemoryRefreshLatencyToleranceNoContext` (from DPC-ISR lat.reg)
- `Latency` (from DPC-ISR lat.reg)
- `MaxIAverageGraphicsLatencyInOneBucket` (from DPC-ISR lat.reg)
- `MiracastPerfTrackGraphicsLatency` (from DPC-ISR lat.reg)
- `MonitorLatencyTolerance` (from DPC-ISR lat.reg)
- `MonitorRefreshLatencyTolerance` (from DPC-ISR lat.reg)
- `TransitionLatency` (from DPC-ISR lat.reg)
**Reversible:** Most UI tweaks in `Regy.reg` are easily reversible by changing 0 to 1.

## 10. Redundant / Windows Handled
- `SvcHostSplitThresholdInKB`: Windows 10 v1703+ already splits services automatically on systems with >3.5GB RAM.
- Many GPU Preemption disables in `NVIDIA T - Copy.reg` may conflict with Hardware-Accelerated GPU Scheduling (HAGS) in Windows 10/11.