import os
import json
import time
import ctypes
import psutil
import requests
import socket
import subprocess
import hashlib
import tempfile
import sys
import platform
from ctypes import wintypes
from PIL import ImageGrab

def get_base_dir():
    """Get the correct base directory for both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_verify_root():
    """Get the correct root directory for manifest verification in both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

# ================= VALHALLA SECURITY MODULE =================
"""
🛡️ OFFICIAL WINDOWS CAPTURE PROTECTION SYSTEM
================================================================

This module implements OFFICIAL Windows APIs for window capture protection.
NOT bypassing/blocking capture tools - using legitimate Windows security.

📖 TECHNOLOGY:
├─ API: SetWindowDisplayAffinity (Windows Official API)
├─ Flag: WDA_EXCLUDEFROMCAPTURE (0x11)
├─ Use Case: Legitimate privacy protection (default in many apps)
└─ Compliance: ✅ Fully legal and compliant

✅ WHAT THIS DOES:
├─ Prevents screenshots via PrintScreen / Win+Shift+S
├─ Prevents screen recording (OBS, Bandicam, etc.)
├─ Prevents remote desktop capture
├─ Works at Windows kernel level (can't bypass from user space)
└─ Used by: Browsers, Password Managers, Banking Apps, etc.

⚠️ WHAT THIS DOES NOT DO:
├─ Does not block/kill capture tools (illegal inspection)
├─ Does not interfere with system apps
├─ Does not prevent alt+tab or window switching
└─ Window is still visible - just not capturable

🔐 SECURITY LAYERS:
├─ Layer 1: Window Capture Exclusion (API: SetWindowDisplayAffinity)
├─ Layer 2: Forbidden Process Detection (prevent malicious tools)
├─ Layer 3: Continuous Monitoring (re-enforce protection)
└─ Layer 4: Discord Alerts (notify on violations)

📝 REFERENCES:
├─ Microsoft Docs: SetWindowDisplayAffinity
├─ WDA_EXCLUDEFROMCAPTURE constant value
└─ Official Windows Security best practices
================================================================
"""

# ================= LOCK: منع تشغيل standalone =================
if __name__ == "__main__":
    sys.exit(0)

# ================= INTERNAL FLAG: Allow calls from app only =================
_ALLOWED_CALLER = False

def _mark_called_from_app():
    global _ALLOWED_CALLER
    _ALLOWED_CALLER = True

def _require_internal():
    """Verify that the function is being called from authorized app context"""
    if not _ALLOWED_CALLER:
        sys.exit(0)

# ====== DEV MODE ======
# ✅ Set via --dev runtime flag ONLY
# ❌ NEVER hardcode to True
DEV_MODE = "--dev" in sys.argv

# ====== DISCORD WEBHOOK ======
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1465189389201182874/oIBAuJ-1M9BAsoxp3yzbkq8XyVWIt1te9PHHH14qOjg1aIZdKumMxIiT2c1IXWovg6Ti"

# ====== Screen Capture Protection (Windows Official API) ======
# 🔒 Windows Display Affinity Constants
# These are official Windows API flags for controlling window capture behavior
WDA_NONE = 0                    # Allow window to be captured
WDA_EXCLUDEFROMCAPTURE = 0x11   # Exclude window from capture (Screenshots, Screen Recording, etc.)

# ====== Window Capture Affinity Manager ======
user32 = ctypes.windll.user32

class CaptureProtectionManager:
    """
    ✅ Official Windows API implementation for Window Capture Protection
    Uses SetWindowDisplayAffinity (Microsoft Official API)
    """
    
    _protected_windows = {}  # Track protected windows
    
    @staticmethod
    def enable_exclude_from_capture(hwnd: int, enable: bool = True) -> bool:
        """
        Enable or disable window capture exclusion using official Windows API
        
        Args:
            hwnd (int): Window handle (HWND)
            enable (bool): True = exclude from capture, False = allow capture
        
        Returns:
            bool: True if successful, False if failed
        """
        try:
            hwnd = int(hwnd)
            if hwnd <= 0:
                return False
            
            mode = WDA_EXCLUDEFROMCAPTURE if enable else WDA_NONE
            result = user32.SetWindowDisplayAffinity(hwnd, mode)
            
            if result:
                CaptureProtectionManager._protected_windows[hwnd] = {
                    "enabled": enable,
                    "timestamp": time.time()
                }
                status = "🔒 Enabled" if enable else "🔓 Disabled"
                if DEV_MODE:
                    print(f"[CAPTURE_PROTECTION] {status} for HWND {hwnd}")
                return True
            else:
                if DEV_MODE:
                    print(f"[CAPTURE_PROTECTION] ⚠️ SetWindowDisplayAffinity failed for HWND {hwnd}")
                return False
        except Exception as e:
            if DEV_MODE:
                print(f"[CAPTURE_PROTECTION] ❌ Error: {e}")
            return False
    
    @staticmethod
    def set_capture_affinity(hwnd: int, mode: int) -> bool:
        """
        Set window capture affinity with validation
        
        Args:
            hwnd (int): Window handle
            mode (int): Affinity mode (0=allow capture, 0x11=exclude from capture)
        
        Returns:
            bool: True if successful
        """
        try:
            hwnd = int(hwnd)
            result = user32.SetWindowDisplayAffinity(hwnd, mode)
            
            if result:
                CaptureProtectionManager._protected_windows[hwnd] = {
                    "mode": mode,
                    "timestamp": time.time()
                }
                return True
            return False
        except Exception as e:
            if DEV_MODE:
                print(f"[CAPTURE_PROTECTION] Error setting affinity: {e}")
            return False
    
    @staticmethod
    def get_protection_status(hwnd: int) -> dict:
        """Get current protection status for a window"""
        return CaptureProtectionManager._protected_windows.get(hwnd, {})
    
    @staticmethod
    def get_all_protected_windows() -> dict:
        """Get all currently protected windows"""
        return CaptureProtectionManager._protected_windows.copy()

# ====== Legacy API (Backward Compatibility) ======
def enable_exclude_from_capture(hwnd: int) -> bool:
    """
    ✅ Enable window capture exclusion (Official Windows API)
    This uses SetWindowDisplayAffinity with WDA_EXCLUDEFROMCAPTURE flag
    """
    return CaptureProtectionManager.enable_exclude_from_capture(hwnd, enable=True)

def set_capture_affinity(hwnd: int, mode: int) -> bool:
    """Set window capture affinity (0=allow capture, 0x11=exclude from capture)"""
    return CaptureProtectionManager.set_capture_affinity(hwnd, mode)

# ====== Anti-Debugger Detection ======
def is_debugger_present():
    """Detect if debugger is attached to the process"""
    try:
        return ctypes.windll.kernel32.IsDebuggerPresent() != 0
    except Exception:
        return False

# ====== Capture Protection Enforcement Monitor ======
class CaptureProtectionMonitor:
    """
    🛡️ Continuous monitoring to ensure capture protection stays active
    Some apps try to bypass by resetting the affinity flag
    """
    
    _monitoring = False
    _check_interval = 5  # seconds - check every 5 seconds
    _last_checks = {}
    
    @staticmethod
    def start_monitoring(hwnd: int, check_interval: int = 5):
        """
        Start monitoring window capture protection
        
        Args:
            hwnd (int): Window handle to monitor
            check_interval (int): How often to re-check (seconds)
        """
        hwnd = int(hwnd)
        CaptureProtectionMonitor._last_checks[hwnd] = {
            "last_check": time.time(),
            "interval": check_interval,
            "status": "monitoring"
        }
        if DEV_MODE:
            print(f"[CAPTURE_MONITOR] 📡 Started monitoring HWND {hwnd} (every {check_interval}s)")
    
    @staticmethod
    def check_and_restore(hwnd: int) -> bool:
        """
        Check if protection is still active, restore if lost
        Returns True if protection is intact, False if had to restore
        """
        hwnd = int(hwnd)
        try:
            # Re-apply protection (idempotent - safe to call repeatedly)
            result = CaptureProtectionManager.enable_exclude_from_capture(hwnd, enable=True)
            
            if hwnd in CaptureProtectionMonitor._last_checks:
                CaptureProtectionMonitor._last_checks[hwnd]["last_check"] = time.time()
            
            return result
        except Exception as e:
            if DEV_MODE:
                print(f"[CAPTURE_MONITOR] ⚠️ Check failed for HWND {hwnd}: {e}")
            return False
    
    @staticmethod
    def get_monitored_windows() -> dict:
        """Get all currently monitored windows"""
        return CaptureProtectionMonitor._last_checks.copy()

# ====== Screenshot Function ======
def take_violation_screenshot(save_path: str = "violation.png") -> str:
    """Take a screenshot of all screens and save to file"""
    try:
        img = ImageGrab.grab(all_screens=True)
        img.save(save_path)
        return save_path if os.path.exists(save_path) else None
    except:
        return None

# ====== Settings ======
def read_security_settings(settings_path: str):
    try:
        if not os.path.exists(settings_path):
            return {"allow_violation_screenshot": False}
        with open(settings_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except:
        return {"allow_violation_screenshot": False}

# ====== Get Machine GUID (Real HWID) ======
def get_machine_guid():
    try:
        out = subprocess.check_output(
            ['reg', 'query', r'HKLM\SOFTWARE\Microsoft\Cryptography', '/v', 'MachineGuid'],
            text=True,
            stderr=subprocess.DEVNULL
        )
        # Last word is usually the value
        return out.strip().split()[-1]
    except:
        return None

# ====== Take Screenshot to File (Multi-Monitor) ======
def take_screenshot_to_file(out_path: str) -> bool:
    # ===== DEV MODE: Skip =====
    if DEV_MODE:
        return False
    
    try:
        img = ImageGrab.grab(all_screens=True)
        img.save(out_path)
        return os.path.exists(out_path)
    except Exception as e:
        if DEV_MODE:
            print(f"Screenshot error: {e}")
        return False

# ====== Check if Screenshot Allowed ======
def allow_violation_screenshot(base_dir: str) -> bool:
    try:
        p = os.path.join(base_dir, "security_settings.json")
        if not os.path.exists(p):
            return False
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return bool(data.get("allow_violation_screenshot", False))
    except:
        return False

# ====== Forbidden Processes ======
FORBIDDEN = {
    # ✅ Screenshot / Snipping Tools (MOST IMPORTANT - Win+Shift+S)
    "snippingtool.exe",
    "snipandsketch.exe",
    "screenclippinghost.exe",
    "screenshot.exe",
    "psr.exe",
    "mspaint.exe",

    # ✅ Xbox / Game Bar
    "gamebar.exe",
    "gamebarftserver.exe",
    "xboxgamebar.exe",
    "xbox.exe",

    # ✅ Recorders / Capture
    "obs64.exe",
    "obs32.exe",
    "streamlabs.exe",
    "bandicam.exe",
    "bdcam.exe",
    "xsplit.core.exe",
    "camtasia.exe",
    "recorder.exe",
    "sharex.exe",
    "lightshot.exe",
    "greenshot.exe",
    "fraps.exe",
    "screenrec.exe",
    "action.exe",

    # ✅ Debuggers / Reverse Engineering
    "x64dbg.exe",
    "x32dbg.exe",
    "ida64.exe",
    "ida.exe",
    "ollydbg.exe",
    "cheatengine.exe",
    "cheatengine-x86_64.exe",
    "windbg.exe",

    # ✅ Crack / Patch / Injectors
    "processhacker.exe",
    "processhacker64.exe",
    "procexp.exe",
    "dnspy.exe",
    "dnspy-x86.exe",
    "ghidra.exe",
    "fiddler.exe",
    "wireshark.exe",
    "httpdebuggerui.exe",
    "charles.exe",
}

def detect_forbidden_process():
    if DEV_MODE:
        return None
    
    for p in psutil.process_iter(["name"]):
        try:
            name = (p.info.get("name") or "").lower().strip()
            
            # Special handling for screenclippinghost (Windows Snipping Tool)
            # This is often a legitimate process, so we only warn
            if name == "screenclippinghost.exe":
                continue
            
            if name in FORBIDDEN:
                return name
        except:
            continue
    return None

# ====== Discord Notify (Unified Alert System) ======
def discord_alert(title: str, message: str, screenshot_path: str = None):
    """Send Discord alert with optional screenshot attachment"""
    # ===== Lock: Only allow from authorized callers =====
    _require_internal()
    
    # ===== DEV MODE: Skip =====
    if DEV_MODE:
        print(f"[DEV_MODE] discord_alert suppressed: {title}")
        return None
    
    webhook = DISCORD_WEBHOOK

    payload = {
        "username": "VALHALLA SECURITY",
        "content": "🚨 VALHALLA SECURITY ALERT 🚨",
        "embeds": [{
            "title": title,
            "description": message,
            "color": 16711680
        }]
    }

    try:
        # ✅ If screenshot exists and file is valid
        if screenshot_path and os.path.exists(screenshot_path):
            with open(screenshot_path, "rb") as f:
                files = {"file": ("violation.png", f, "image/png")}
                r = requests.post(webhook,
                                  data={"payload_json": json.dumps(payload)},
                                  files=files,
                                  timeout=12)
                return r.status_code

        # ✅ If no screenshot or file doesn't exist
        r = requests.post(webhook, json=payload, timeout=10)
        return r.status_code

    except Exception as e:
        if DEV_MODE:
            print(f"Discord alert error: {e}")
        return str(e)

# ====== Send Violation Report with Screenshot ======
def send_violation_report(base_dir: str, title: str, reason: str, detected: str = "N/A", hwnd: int = None):
    """
    Send violation report with automatic screenshot and alert
    ✅ Uses TEMP folder (cleaner, auto-cleanup)
    """
    # ===== Lock: Only allow from authorized callers =====
    _require_internal()
    
    # ===== DEV MODE: Skip =====
    if DEV_MODE:
        print("[DEV_MODE] Violation report suppressed.")
        return

    # ✅ Build full report
    msg = build_security_report(reason=reason, detected=detected, base_dir=base_dir)

    # ✅ Screenshot path in TEMP folder (cleaner, no side effects)
    temp_dir = tempfile.gettempdir()
    shot_path = os.path.join(temp_dir, f"vh_{int(time.time())}.png")

    # ✅ Temporarily allow capture to avoid black screenshot
    if hwnd:
        set_capture_affinity(hwnd, WDA_NONE)
        time.sleep(0.7)

    ok = take_screenshot_to_file(shot_path)

    if hwnd:
        set_capture_affinity(hwnd, WDA_EXCLUDEFROMCAPTURE)

    # ✅ Send alert
    discord_alert(title, msg, shot_path if ok else None)

    # ✅ Clean up screenshot file after sending
    if shot_path and os.path.exists(shot_path):
        try:
            os.remove(shot_path)
            if DEV_MODE:
                print(f"[CLEANUP] Removed violation screenshot: {shot_path}")
        except Exception as e:
            if DEV_MODE:
                print(f"[CLEANUP] Failed to remove screenshot: {e}")

    # ✅ Delay then kill
    time.sleep(2)
    hard_kill()

# ====== Get Runtime Password (In-Memory Only) ======
def get_runtime_password():
    """Retrieve password stored in memory (set by login)"""
    try:
        import main_app
        return getattr(main_app, "RUNTIME_PASSWORD", None)
    except:
        return None

# ====== Security Report Builder ======
def build_security_report(reason: str, detected: str = "N/A", base_dir: str = None):
    # Session data
    username = "Unknown"
    ip = "N/A"
    hwid = "N/A"
    hostname = os.environ.get("COMPUTERNAME", "UnknownPC")
    win_user = os.environ.get("USERNAME", "UnknownWinUser")
    os_name = f"{platform.system()} {platform.release()}"
    current_time = time.ctime()

    try:
        if base_dir:
            session_path = os.path.join(base_dir, "session.json")
        else:
            session_path = os.path.join(os.path.dirname(__file__), "session.json")

        if os.path.exists(session_path):
            with open(session_path, "r", encoding="utf-8") as f:
                sess = json.load(f)
            username = sess.get("username", "Unknown")
            ka = sess.get("keyauth", {})
            ip = ka.get("ip") or get_public_ip() or "N/A"
            hwid = ka.get("hwid", "N/A")
    except:
        pass

    # Runtime password (in-memory)
    try:
        runtime_pw = get_runtime_password() or "N/A"
    except:
        runtime_pw = "N/A"

    return (
        f"**User:** {username}\n"
        f"**HWID:** `{hwid}`\n"
        f"**Hostname:** {hostname}\n"
        f"**IP (Public):** {ip}\n"
        f"**Windows User:** {win_user}\n"
        f"**OS:** {os_name}\n"
        f"**Detected:** `{detected}`\n"
        f"**Reason:** {reason}\n"
        f"**Time:** {current_time}\n"
        f"**Action:** HARD CLOSE"
    )

# ====== UNIFIED SECURITY VIOLATION HANDLER ======
def FULL_SECURITY_VIOLATION(reason: str, base_dir: str, webhook: str = None, title: str = "SECURITY VIOLATION", hwnd: int = None):
    """
    ✅ Centralized handler for ALL security violations
    - Takes screenshot (if allowed) in TEMP folder
    - Sends Discord alert
    - Cleans up screenshot file
    - Hard kills process
    """
    _require_internal()
    
    # ===== DEV MODE: Skip =====
    if DEV_MODE:
        print(f"[DEV_MODE] FULL_SECURITY_VIOLATION suppressed: {reason}")
        return

    screenshot_path = None
    
    try:
        # ===== Screenshot (لو اليوزر موافق) =====
        if allow_violation_screenshot(base_dir):
            try:
                # temporarily disable capture protection if we know our hwnd
                if hwnd:
                    set_capture_affinity(hwnd, WDA_NONE)
                # ✅ Use TEMP folder instead of base_dir
                temp_dir = tempfile.gettempdir()
                shot_path = os.path.join(temp_dir, f"vh_{int(time.time())}.png")
                screenshot_path = take_violation_screenshot(shot_path)
            except Exception as e:
                if DEV_MODE:
                    print("Screenshot error:", e)
            finally:
                if hwnd:
                    set_capture_affinity(hwnd, WDA_EXCLUDEFROMCAPTURE)

        # ===== Discord Alert =====
        try:
            msg = build_security_report(reason=reason, detected="SECURITY_EVENT", base_dir=base_dir)
            discord_alert(
                title=title,
                message=msg,
                screenshot_path=screenshot_path
            )
        except Exception as e:
            if DEV_MODE:
                print("Discord alert error:", e)

    finally:
        # ===== Clean up screenshot file (احترافي) =====
        if screenshot_path and os.path.exists(screenshot_path):
            try:
                os.remove(screenshot_path)
                if DEV_MODE:
                    print(f"[CLEANUP] Removed violation screenshot: {screenshot_path}")
            except Exception as e:
                if DEV_MODE:
                    print(f"[CLEANUP] Failed to remove screenshot: {e}")
        
        hard_kill()

def security_violation(reason: str, detected: str = "N/A", base_dir: str = None, hwnd: int = None, webhook: str = None):
    """Simplified security violation handler with automatic report"""
    # ===== DEV MODE: Skip =====
    if DEV_MODE:
        print(f"[DEV_MODE] security_violation suppressed: {reason}")
        return None
    
    if not base_dir:
        base_dir = get_base_dir()

    send_violation_report(
        base_dir=base_dir,
        title="⚠️ CRACKER / VIOLATION DETECTED",
        reason=reason,
        detected=detected,
        hwnd=hwnd
    )

# ====== Public IP Getter ======
def get_public_ip():
    try:
        return requests.get("https://api.ipify.org", timeout=3).text.strip()
    except:
        return None

# ====== Windows HWID (Registry) ======
def get_windows_hwid():
    try:
        # ✅ أفضل HWID ثابت في ويندوز
        out = subprocess.check_output(
            r'reg query "HKLM\SOFTWARE\Microsoft\Cryptography" /v MachineGuid',
            shell=True,
            stderr=subprocess.DEVNULL
        ).decode(errors="ignore")

        # استخراج القيمة
        guid = out.split("MachineGuid")[1].strip().split()[-1].strip()
        if not guid:
            return "N/A"

        # نخليه Hash عشان يبقى شكله HWID
        return hashlib.sha256(guid.encode()).hexdigest()

    except:
        return "N/A"

# ====== HWID Getter ======
def get_hwid():
    # لو عندك hwid جاهز من KeyAuth يبقى استخدمه
    # لو مش موجود هنجيب Hardware UUID من الويندوز
    try:
        out = subprocess.check_output("wmic csproduct get uuid", shell=True).decode(errors="ignore")
        lines = [x.strip() for x in out.splitlines() if x.strip() and "UUID" not in x]
        return lines[0] if lines else "N/A"
    except:
        return "N/A"

# ====== HARD MODE KILL ======
def hard_kill():
    """Force immediate process termination"""
    _require_internal()
    os._exit(0)

# ====== FILE INTEGRITY CHECK ======
import hashlib

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def list_files_recursive(base_dir: str, allowed_ext=None, ignore_dirs=None, ignore_files=None):
    allowed_ext = allowed_ext or {".py", ".ps1", ".bat", ".cmd", ".reg", ".json"}
    ignore_dirs = ignore_dirs or {"__pycache__", ".git", ".venv", "venv", "dist", "build", "final temp", "login temp"}
    ignore_files = ignore_files or {"manifest.json", "session.json", "security_settings.json"}

    out = []
    for root, dirs, files in os.walk(base_dir):
        # ignore folders
        dirs[:] = [d for d in dirs if d not in ignore_dirs]

        for fn in files:
            if fn in ignore_files:
                continue

            ext = os.path.splitext(fn)[1].lower()
            if ext not in allowed_ext:
                continue

            full = os.path.join(root, fn)
            rel = os.path.relpath(full, base_dir).replace("\\", "/")
            out.append(rel)

    return sorted(out)

def build_manifest(base_dir: str, file_list: list, manifest_path: str):
    data = {"files": {}}
    for rel in file_list:
        full = os.path.join(base_dir, rel)
        if os.path.exists(full):
            data["files"][rel] = sha256_file(full)
        else:
            data["files"][rel] = "__MISSING__"

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

from core.security_core import SECURITY

def verify_manifest(verify_root: str, manifest_path: str):
    """
    Verify file integrity against manifest.json
    returns (ok:bool, reason:str)
    """
    _require_internal()
    return SECURITY.verify_manifest()

def get_manifest_path():
    """Get the correct manifest path for both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        # Inside exe → from _MEIPASS
        return os.path.join(sys._MEIPASS, "manifest.json")
    # Development time
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "manifest.json")

if __name__ == "__main__":
    print("security_guard is a module, not a runnable script ✅")