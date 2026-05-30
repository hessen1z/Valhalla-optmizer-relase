# VALHALLA Optimizer: Missing Tweaks Gap Analysis

This report contains only the tweaks from the reference files that are **NOT** currently implemented in the VALHALLA optimizer. It excludes any duplicate keys and existing tweaks.

## 🏆 Prioritized Action Plan

### 🟢 High Value Safe Tweaks (Implement First)
- **NetworkThrottlingIndex** (Network/Responsiveness) - *Useful. Helps prioritize games over background multimedia.*
- **SystemResponsiveness** (Network/Responsiveness) - *Useful. Helps prioritize games over background multimedia.*

### 🟡 Advanced Optional Tweaks (Implement with Toggles)
- **DisableMshybridNvsrSwitch** (NVIDIA) - *Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.*
- **DisablePreemption** (NVIDIA) - *Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.*
- **DisableCudaContextPreemption** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **EnableCEPreemption** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **DisablePreemptionOnS3S4** (NVIDIA) - *Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.*
- **EnableTiledDisplay** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **UvmDisable** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **LogWarningEntries** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **LogPagingEntries** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **LogEventEntries** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **LogErrorEntries** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **ComputePreemption** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **DisplayPowerSaving** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*
- **EnablePreemption** (NVIDIA) - *Debatable. Sometimes helpful for absolute minimum latency.*

### 🔴 Unsafe / Outdated / Placebo (Avoid or Warn heavily)
- **SvcHostSplitThresholdInKB** (Memory) - *No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.*
- **SvcHostSplitThresholdInKB** (Memory) - *No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.*
- **SvcHostSplitThresholdInKB** (Memory) - *No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.*
- **Command** (Cleanup/Boot) - *BCDEDIT commands can break boot. Temp clearing is fine but often overdone.*
- **Command** (Cleanup/Boot) - *BCDEDIT commands can break boot. Temp clearing is fine but often overdone.*
- **ExitLatency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **ExitLatencyCheckEnabled** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **Latency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **LatencyToleranceDefault** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **LatencyToleranceFSVP** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **LatencyTolerancePerfOverride** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **LatencyToleranceScreenOffIR** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **RtlCapabilityCheckLatency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyActivelyUsed** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyIdleLongTime** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyIdleMonitorOff** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyIdleNoContext** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyIdleShortTime** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultD3TransitionLatencyIdleVeryLongTime** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceIdle0** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceIdle0MonitorOff** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceIdle1** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceIdle1MonitorOff** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceMemory** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceNoContext** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceNoContextMonitorOff** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceOther** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultLatencyToleranceTimerPeriod** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultMemoryRefreshLatencyToleranceActivelyUsed** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultMemoryRefreshLatencyToleranceMonitorOff** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **DefaultMemoryRefreshLatencyToleranceNoContext** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **Latency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **MaxIAverageGraphicsLatencyInOneBucket** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **MiracastPerfTrackGraphicsLatency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **MonitorLatencyTolerance** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **MonitorRefreshLatencyTolerance** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **TransitionLatency** (DPC/ISR) - *Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.*
- **PriorityControl** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **DisableOverlappedExecution** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **TimeIncrement** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **QuantumLength** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **Win32PrioritySeparation** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **Win32PrioritySeparation** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **GlobalTimerResolutionRequests** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*
- **ThreadDpcEnable** (Kernel) - *Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.*

---

## 🔍 Detailed Gap Analysis

### 📂 Category: Cleanup/Boot
**Source:** `CLEAN1.bat`
- **Command:** `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** BCDEDIT commands can break boot. Temp clearing is fine but often overdone.
- **Suggested Implementation:** Extract only the temp cleanup commands, discard the BCDEDIT commands.

**Source:** `CLEAN2.bat`
- **Command:** `FOR /F "tokens=1, 2 * " %%V IN ('bcdedit') DO SET adminTest=%%V`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** BCDEDIT commands can break boot. Temp clearing is fine but often overdone.
- **Suggested Implementation:** Extract only the temp cleanup commands, discard the BCDEDIT commands.

### 📂 Category: DPC/ISR
**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `ExitLatency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `ExitLatencyCheckEnabled`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `Latency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `LatencyToleranceDefault`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `LatencyToleranceFSVP`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `LatencyTolerancePerfOverride`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `LatencyToleranceScreenOffIR`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `RtlCapabilityCheckLatency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyActivelyUsed`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyIdleLongTime`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyIdleMonitorOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyIdleNoContext`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyIdleShortTime`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultD3TransitionLatencyIdleVeryLongTime`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceIdle0`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceIdle0MonitorOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceIdle1`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceIdle1MonitorOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceMemory`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceNoContext`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceNoContextMonitorOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceOther`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultLatencyToleranceTimerPeriod`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultMemoryRefreshLatencyToleranceActivelyUsed`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultMemoryRefreshLatencyToleranceMonitorOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `DefaultMemoryRefreshLatencyToleranceNoContext`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `Latency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `MaxIAverageGraphicsLatencyInOneBucket`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `MiracastPerfTrackGraphicsLatency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `MonitorLatencyTolerance`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `MonitorRefreshLatencyTolerance`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

**Source:** `DPC-ISR lat.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Power`
- **Value Name:** `TransitionLatency`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental / Dangerous
- **Modern Windows Usefulness:** Highly subjective. Can reduce latency but may cause DPC WATCHDOG BSODs or audio stuttering.
- **Suggested Implementation:** Add as an advanced opt-in toggle in the Driver Settings UI.

### 📂 Category: GPU
**Source:** `mpo_disable.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\Dwm`
- **Value Name:** `OverlayTestMode`
- **Value Data:** `dword:00000005`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Highly useful. Disabling MPO fixes stuttering and black screens on modern Windows 10/11 with multi-monitor setups.
- **Suggested Implementation:** Add to Display/GPU optimization batch script.

### 📂 Category: Kernel
**Source:** `Kernel.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `PriorityControl`
- **Value Data:** `dword:00000032`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `Kernel.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `DisableOverlappedExecution`
- **Value Data:** `dword:00000000`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `Kernel.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `TimeIncrement`
- **Value Data:** `dword:0000000f`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `Kernel.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `QuantumLength`
- **Value Data:** `dword:00000014`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `LOWEST QU 24 hex.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\PriorityControl`
- **Value Name:** `Win32PrioritySeparation`
- **Value Data:** `dword:00000024`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\PriorityControl`
- **Value Name:** `Win32PrioritySeparation`
- **Value Data:** `dword:00000026`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `GlobalTimerResolutionRequests`
- **Value Data:** `dword:00000001`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

**Source:** `ThrdDpcDi.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\kernel`
- **Value Name:** `ThreadDpcEnable`
- **Value Data:** `dword:00000000`
- **Risk Level:** Dangerous
- **Modern Windows Usefulness:** Dangerous on modern systems. Overriding QuantumLength and TimeIncrement breaks the modern Windows thread scheduler.
- **Suggested Implementation:** Avoid implementing, or hide behind extreme warnings.

### 📂 Category: Memory
**Source:** `16GB Ram.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\ControlSet001\Control`
- **Value Name:** `SvcHostSplitThresholdInKB`
- **Value Data:** `dword:16777216`
- **Risk Level:** Placebo
- **Modern Windows Usefulness:** No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.
- **Suggested Implementation:** Do not implement. (Or implement as a placebo toggle for users who insist).

**Source:** `32GB Ram.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\ControlSet001\Control`
- **Value Name:** `SvcHostSplitThresholdInKB`
- **Value Data:** `dword:33554432`
- **Risk Level:** Placebo
- **Modern Windows Usefulness:** No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.
- **Suggested Implementation:** Do not implement. (Or implement as a placebo toggle for users who insist).

**Source:** `8GB Ram.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\ControlSet001\Control`
- **Value Name:** `SvcHostSplitThresholdInKB`
- **Value Data:** `dword:8388608`
- **Risk Level:** Placebo
- **Modern Windows Usefulness:** No longer useful. Windows 10 v1703+ splits Svchost automatically based on total system RAM.
- **Suggested Implementation:** Do not implement. (Or implement as a placebo toggle for users who insist).

### 📂 Category: NVIDIA
**Source:** `NVIDIA DisableMshybridNvsrSwitch.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\services\nvlddmkm`
- **Value Name:** `DisableMshybridNvsrSwitch`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.
- **Suggested Implementation:** Add to an advanced NVIDIA specific menu with a warning.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `DisablePreemption`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.
- **Suggested Implementation:** Add to an advanced NVIDIA specific menu with a warning.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `DisableCudaContextPreemption`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `EnableCEPreemption`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `DisablePreemptionOnS3S4`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Conflicting. Modern Windows relies on HAGS which replaces software preemption. Disabling it manually may conflict.
- **Suggested Implementation:** Add to an advanced NVIDIA specific menu with a warning.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `EnableTiledDisplay`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `UvmDisable`
- **Value Data:** `dword:00000001`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `LogWarningEntries`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `LogPagingEntries`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `LogEventEntries`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `LogErrorEntries`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm`
- **Value Name:** `ComputePreemption`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\nvlddmkm\Global\NVTweak`
- **Value Name:** `DisplayPowerSaving`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

**Source:** `NVIDIA T - Copy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Scheduler`
- **Value Name:** `EnablePreemption`
- **Value Data:** `dword:00000000`
- **Risk Level:** Experimental
- **Modern Windows Usefulness:** Debatable. Sometimes helpful for absolute minimum latency.
- **Suggested Implementation:** Add to advanced NVIDIA profile inspector script.

### 📂 Category: Network/Responsiveness
**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile`
- **Value Name:** `NetworkThrottlingIndex`
- **Value Data:** `dword:ffffffff`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful. Helps prioritize games over background multimedia.
- **Suggested Implementation:** Add to Network/Gaming batch script.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile`
- **Value Name:** `SystemResponsiveness`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful. Helps prioritize games over background multimedia.
- **Suggested Implementation:** Add to Network/Gaming batch script.

### 📂 Category: UI/OS Settings
**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell`
- **Value Name:** `Path`
- **Value Data:** `"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell`
- **Value Name:** `ExecutionPolicy`
- **Value Data:** `"RemoteSigned"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell`
- **Value Name:** `Path`
- **Value Data:** `"C:\\Windows\\SysWOW64\\WindowsPowerShell\\v1.0\\powershell.exe"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\Microsoft\PowerShell\1\ShellIds\Microsoft.PowerShell`
- **Value Name:** `ExecutionPolicy`
- **Value Data:** `"RemoteSigned"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `TaskbarMn`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `ShowTaskViewButton`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Search`
- **Value Name:** `SearchboxTaskbarMode`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `HideSCAMeetNow`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Policies\Microsoft\Windows\Explorer`
- **Value Name:** `DisableNotificationCenter`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds`
- **Value Name:** `EnableFeeds`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer`
- **Value Name:** `EnableAutoTray`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Windows\Explorer`
- **Value Name:** `ShowOrHideMostUsedApps`
- **Value Data:** `dword:00000002`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Policies\Microsoft\Windows\Explorer`
- **Value Name:** `ShowOrHideMostUsedApps`
- **Value Data:** `-`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `NoStartMenuMFUprogramsList`
- **Value Data:** `-`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `NoInstrumentation`
- **Value Data:** `-`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `NoStartMenuMFUprogramsList`
- **Value Data:** `-`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `NoInstrumentation`
- **Value Data:** `-`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Windows\Explorer`
- **Value Name:** `HideRecentlyAddedApps`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer`
- **Value Name:** `HideRecentlyAddedApps`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `Start_TrackDocs`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize`
- **Value Name:** `AppsUseLightTheme`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize`
- **Value Name:** `SystemUsesLightTheme`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize`
- **Value Name:** `AppsUseLightTheme`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent`
- **Value Name:** `StartColorMenu`
- **Value Data:** `dword:ff3d3f41`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent`
- **Value Name:** `AccentColorMenu`
- **Value Data:** `dword:ff484a4c`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent`
- **Value Name:** `AccentPalette`
- **Value Data:** `hex(3):DF,DE,DC,00,A6,A5,A1,00,68,65,62,00,4C,4A,48,00,41,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `EnableWindowColorization`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `AccentColor`
- **Value Data:** `dword:ff484a4c`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `ColorizationColor`
- **Value Data:** `dword:c44c4a48`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `ColorizationAfterglow`
- **Value Data:** `dword:c44c4a48`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Dsh`
- **Value Name:** `AllowNewsAndInterests`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `LogPixels`
- **Value Data:** `dword:00000096`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `Win8DpiScaling`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `EnablePerProcessSystemDPI`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop\WindowMetrics`
- **Value Name:** `AppliedDPI`
- **Value Data:** `dword:00000096`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Authentication\LogonUI\BootAnimation`
- **Value Name:** `DisableStartupSound`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Mouse`
- **Value Name:** `MouseSpeed`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Mouse`
- **Value Name:** `MouseThreshold1`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Mouse`
- **Value Name:** `MouseThreshold2`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `AppStarting`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Arrow`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `ContactVisualization`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Crosshair`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `GestureVisualization`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Hand`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Help`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `IBeam`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `No`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `NWPen`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Scheme Source`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `SizeAll`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `SizeNESW`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `SizeNS`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `SizeNWSE`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `SizeWE`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `UpArrow`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `Wait`
- **Value Data:** `hex(2):00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Cursors`
- **Value Name:** `@`
- **Value Data:** `""`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\Origin Client Service`
- **Value Name:** `Start`
- **Value Data:** `dword:00000004`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\Origin Web Helper Service`
- **Value Name:** `Start`
- **Value Data:** `dword:00000004`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Explorer\FlyoutMenuSettings`
- **Value Name:** `ShowLockOption`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\FlyoutMenuSettings`
- **Value Name:** `ShowSleepOption`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power`
- **Value Name:** `HibernateEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Power\PowerThrottling`
- **Value Name:** `PowerThrottlingOff`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `Affinity`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `Background Only`
- **Value Data:** `"False"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `Clock Rate`
- **Value Data:** `dword:00002710`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `GPU Priority`
- **Value Data:** `dword:00000008`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `Priority`
- **Value Data:** `dword:00000006`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `Scheduling Category`
- **Value Data:** `"High"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games`
- **Value Name:** `SFIO Priority`
- **Value Data:** `"High"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\VideoSettings`
- **Value Name:** `VideoQualityOnBattery`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects`
- **Value Name:** `VisualFXSetting`
- **Value Data:** `dword:3`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `UserPreferencesMask`
- **Value Data:** `hex(2):90,12,03,80,10,00,00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop\WindowMetrics`
- **Value Name:** `MinAnimate`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `TaskbarAnimations`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `EnableAeroPeek`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM`
- **Value Name:** `AlwaysHibernateThumbnails`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `IconsOnly`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `ListviewAlphaSelect`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `DragFullWindows`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `FontSmoothing`
- **Value Data:** `"2"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `ListviewShadow`
- **Value Data:** `dword:0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Remote Assistance`
- **Value Name:** `fAllowToGetHelp`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\System\GameConfigStore`
- **Value Name:** `GameDVR_Enabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `AppCaptureEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\GameBar`
- **Value Name:** `UseNexusForGameBarEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `AudioEncodingBitrate`
- **Value Data:** `dword:0001f400`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `AudioCaptureEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `CustomVideoEncodingBitrate`
- **Value Data:** `dword:003d0900`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `CustomVideoEncodingHeight`
- **Value Data:** `dword:000002d0`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `CustomVideoEncodingWidth`
- **Value Data:** `dword:00000500`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `HistoricalBufferLength`
- **Value Data:** `dword:0000001e`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `HistoricalBufferLengthUnit`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `HistoricalCaptureEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `HistoricalCaptureOnBatteryAllowed`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `HistoricalCaptureOnWirelessDisplayAllowed`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `MaximumRecordLength`
- **Value Data:** `hex(b):00,D0,88,C3,10,00,00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VideoEncodingBitrateMode`
- **Value Data:** `dword:00000002`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VideoEncodingResolutionMode`
- **Value Data:** `dword:00000002`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VideoEncodingFrameRateMode`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `EchoCancellationEnabled`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `CursorCaptureEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleGameBar`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleGameBar`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKSaveHistoricalVideo`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMSaveHistoricalVideo`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleRecording`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleRecording`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKTakeScreenshot`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMTakeScreenshot`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleRecordingIndicator`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleRecordingIndicator`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleMicrophoneCapture`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleMicrophoneCapture`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleCameraCapture`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleCameraCapture`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKToggleBroadcast`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `VKMToggleBroadcast`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `MicrophoneCaptureEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `SystemAudioGain`
- **Value Data:** `hex(b):10,27,00,00,00,00,00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\GameDVR`
- **Value Name:** `MicrophoneGain`
- **Value Data:** `hex(b):10,27,00,00,00,00,00,00`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\location`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam`
- **Value Name:** `Value`
- **Value Data:** `"Allow"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Speech_OneCore\Settings\VoiceActivation\UserPreferenceForAllApps`
- **Value Name:** `AgentActivationEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Speech_OneCore\Settings\VoiceActivation\UserPreferenceForAllApps`
- **Value Name:** `AgentActivationLastUsed`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\userAccountInformation`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\contacts`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\appointments`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\phoneCall`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\phoneCallHistory`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\email`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\userDataTasks`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\chat`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\radios`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\bluetoothSync`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\appDiagnostics`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\documentsLibrary`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\downloadsFolder`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\musicLibrary`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\picturesLibrary`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\videosLibrary`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\broadFileSystemAccess`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\graphicsCaptureWithoutBorder`
- **Value Name:** `Value`
- **Value Data:** `"Deny"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\graphicsCaptureProgrammatic`
- **Value Name:** `Value`
- **Value Data:** `"Allow"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Policies\Microsoft\Windows\EdgeUI`
- **Value Name:** `DisableMFUTracking`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Windows\EdgeUI`
- **Value Name:** `DisableMFUTracking`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\SearchSettings`
- **Value Name:** `SafeSearchMode`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\SearchSettings`
- **Value Name:** `IsAADCloudSearchEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\SearchSettings`
- **Value Name:** `IsMSACloudSearchEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\PushNotifications`
- **Value Name:** `ToastEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Notifications\Settings\Windows.SystemToast.SecurityAndMaintenance`
- **Value Name:** `Enabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Notifications\Settings\windows.immersivecontrolpanel_cw5n1h2txyewy!microsoft.windows.immersivecontrolpanel`
- **Value Name:** `Enabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Notifications\Settings\Windows.SystemToast.CapabilityAccess`
- **Value Name:** `Enabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Notifications\Settings\Windows.SystemToast.StartupApp`
- **Value Name:** `Enabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$$windows.data.notifications.quiethourssettings\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,B4,67,2B,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$quietmomentfullscreen$windows.data.notifications.quietmoment\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,97,1D,2D,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$quietmomentgame$windows.data.notifications.quietmoment\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,6C,39,2D,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$quietmomentpostoobe$windows.data.notifications.quietmoment\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,06,54,2D,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$quietmomentpresentation$windows.data.notifications.quietmoment\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,83,6E,2D,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\$quietmomentscheduled$windows.data.notifications.quietmoment\Current`
- **Value Name:** `Data`
- **Value Data:** `hex(3):02,00,00,00,2E,8A,2D,68,F0,0B,D8,01,00,00,00,00,43,42,01,00,\`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\ScreenMagnifier`
- **Value Name:** `FollowCaret`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\ScreenMagnifier`
- **Value Name:** `FollowNarrator`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\ScreenMagnifier`
- **Value Name:** `FollowMouse`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\ScreenMagnifier`
- **Value Name:** `FollowFocus`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator`
- **Value Name:** `IntonationPause`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator`
- **Value Name:** `ReadHints`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator`
- **Value Name:** `ErrorNotificationType`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator`
- **Value Name:** `EchoChars`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator`
- **Value Name:** `EchoWords`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator\NarratorHome`
- **Value Name:** `MinimizeType`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator\NarratorHome`
- **Value Name:** `AutoStart`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\SOFTWARE\Microsoft\Narrator\NoRoam`
- **Value Name:** `EchoToggleKeys`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator\NoRoam`
- **Value Name:** `DuckAudio`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator\NoRoam`
- **Value Name:** `WinEnterLaunchEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator\NoRoam`
- **Value Name:** `ScriptingEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator\NoRoam`
- **Value Name:** `OnlineServicesEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator`
- **Value Name:** `NarratorCursorHighlight`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Narrator`
- **Value Name:** `CoupleNarratorCursorKeyboard`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Ease of Access`
- **Value Name:** `selfvoice`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Ease of Access`
- **Value Name:** `selfscan`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility`
- **Value Name:** `Sound on Activation`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility`
- **Value Name:** `Warning Sounds`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\HighContrast`
- **Value Name:** `Flags`
- **Value Data:** `"4194"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\Keyboard Response`
- **Value Name:** `AutoRepeatRate`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\Keyboard Response`
- **Value Name:** `AutoRepeatDelay`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\MouseKeys`
- **Value Name:** `MaximumSpeed`
- **Value Data:** `"39"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\MouseKeys`
- **Value Name:** `TimeToMaximumSpeed`
- **Value Data:** `"3000"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SoundSentry`
- **Value Name:** `Flags`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SoundSentry`
- **Value Name:** `FSTextEffect`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SoundSentry`
- **Value Name:** `TextEffect`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SoundSentry`
- **Value Name:** `WindowsEffect`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SlateLaunch`
- **Value Name:** `ATapp`
- **Value Data:** `""`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Accessibility\SlateLaunch`
- **Value Name:** `LaunchAT`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\DriverSearching`
- **Value Name:** `SearchOrderConfig`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\NVIDIA Corporation\NvTray`
- **Value Name:** `StartOnLogin`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\Maintenance`
- **Value Name:** `MaintenanceDisabled`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System`
- **Value Name:** `DisableAutomaticRestartSignOn`
- **Value Data:** `dword:00000001`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_LOCAL_MACHINE\SYSTEM\Maps`
- **Value Name:** `AutoUpdateEnabled`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Regy.reg`
- **Key:** `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced`
- **Value Name:** `MultiTaskingAltTabFilter`
- **Value Data:** `dword:00000003`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `DragFullWindows`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `Win8DpiScaling`
- **Value Data:** `dword:00000000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `DpiScalingVer`
- **Value Data:** `dword:00001000`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `LastUpdated`
- **Value Data:** `dword:ffffffff`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `AutoEndTasks`
- **Value Data:** `"1"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `MenuShowDelay`
- **Value Data:** `"0"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.

**Source:** `Responsiveness.reg`
- **Key:** `HKEY_CURRENT_USER\Control Panel\Desktop`
- **Value Name:** `Pattern Upgrade`
- **Value Data:** `"TRUE"`
- **Risk Level:** Safe
- **Modern Windows Usefulness:** Useful for older PCs, minimal impact on high-end PCs. Good for debloating UI.
- **Suggested Implementation:** Add to a new `Windows_UI_Debloat.bat`.
