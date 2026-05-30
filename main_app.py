import os
import sys

# Prevent direct execution of main_app.py — app should be started from login.py
if __name__ == "__main__":
    print("⛔ main_app blocked – must be launched from login")
    sys.exit(0)

# print("🔥 THIS FILE IS RUNNING:", __file__)

# 🔴 FIX WebEngine FREEZE (Disable GPU)
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu --disable-software-rasterizer"
os.environ["QTWEBENGINE_DISABLE_SANDBOX"] = "1"

import subprocess
import requests
import webbrowser
import sys
import urllib.request
import re
import json
import time
import threading
import zipfile

# ================= PYSIDE6 IMPORTS (EARLY - Before class definitions) =================
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QGridLayout,
    QPushButton, QLabel, QFrame,
    QStackedWidget, QSizePolicy,
    QMessageBox, QProgressBar, QCheckBox,
    QDialog, QScrollArea,
    QTextEdit, QPlainTextEdit,
    QLineEdit, QFileDialog, QComboBox
)
from PySide6.QtCore import (
    Qt, QSize, QThread, QObject, Signal, QPropertyAnimation, QEasingCurve, QUrl, QRect, QTimer,
    QProcess
)
from PySide6.QtGui import QFont, QIcon, QRegion, QPixmap, QDesktopServices, QTextCursor, QTextOption
from PySide6.QtWebEngineWidgets import QWebEngineView

# ================= BASE DIRECTORY SETUP =================
from core.command_engine import ENGINE
from core.path_manager import PATHS
from core.security_core import SECURITY
from core.logger import log

BASE_DIR = PATHS.base_dir
SCRIPTS_DIR = PATHS.scripts_dir
ASSETS_DIR = PATHS.assets_dir

def get_runtime_dir():
    base = os.path.join(os.getenv("APPDATA"), "VALHALLA")
    os.makedirs(base, exist_ok=True)
    return base

RUNTIME_DIR = get_runtime_dir()
SESSION_PATH = os.path.join(RUNTIME_DIR, "session.json")

print("SESSION PATH:", SESSION_PATH)
print("EXISTS:", os.path.exists(SESSION_PATH))

if not os.path.exists(SESSION_PATH):
    sys.exit(0)

try:
    with open(SESSION_PATH, "r", encoding="utf-8") as f:
        sess = json.load(f)
    if not sess.get("username"):
        sys.exit(0)
except Exception:
    sys.exit(0)

from security_guard import (
    enable_exclude_from_capture,
    detect_forbidden_process,
    discord_alert,
    hard_kill,
    verify_manifest,
    take_violation_screenshot,
    set_capture_affinity,
    send_violation_report,
    build_security_report,
    DISCORD_WEBHOOK,
    _mark_called_from_app,
    FULL_SECURITY_VIOLATION,
    CaptureProtectionManager,
    CaptureProtectionMonitor
)

# ================= TOOL TERMINAL IMPORT =================
from tool_terminal import ToolTerminal

class ScriptRunner(QThread):
    """Non-blocking script runner using QThread and QProcess"""
    finished = Signal(bool)  # (success)
    output_ready = Signal(str)  # (output)

    def __init__(self, script_path, shell=True):
        super().__init__()
        self.script_path = script_path
        self.shell = shell
        self.proc = None
        self.output = ""

    def run(self):
        """Execute script in background thread"""
        if not os.path.exists(self.script_path):
            self.output = f"❌ Script not found: {self.script_path}"
            self.finished.emit(False)
            return

        try:
            # Use QProcess for non-blocking execution
            self.proc = None  # GHOST KILLED
            self.proc.setProcessChannelMode(QProcess.MergedChannels)
            self.proc.readyReadStandardOutput.connect(self._on_output)

            # PowerShell scripts
            if self.script_path.lower().endswith(".ps1"):
                cmd = "powershell"
                args = [
                    "-NoExit",
                    "-NoProfile",
                    "-ExecutionPolicy", "Bypass",
                    "-File", self.script_path
                ]
                self.proc.start(cmd, args)

            # CMD / BAT scripts
            elif self.script_path.lower().endswith((".bat", ".cmd")):
                cmd = "cmd.exe"
                args = ["/c", self.script_path]
                self.proc.start(cmd, args)

            # REG files
            elif self.script_path.lower().endswith(".reg"):
                cmd = "reg.exe"
                args = ["import", self.script_path]
                self.proc.start(cmd, args)

            else:
                self.output = f"❌ Unsupported script type: {self.script_path}"
                self.finished.emit(False)
                return

            # Wait for process to finish (non-blocking on main thread)
            if self.proc.waitForFinished(300000):  # 5 minute timeout
                self.output = self.proc.readAllStandardOutput().data().decode(errors='ignore')
                success = self.proc.exitCode() == 0
                self._handle_result(self.output, success)
                self.finished.emit(success)
            else:
                self.output = "⚠ Process timeout after 5 minutes"
                self.finished.emit(False)

        except Exception as e:
            self.output = f"❌ Error running script: {str(e)}"
            self.finished.emit(False)

    def _on_output(self):
        """Handle real-time output from process"""
        if self.proc:
            output = self.proc.readAllStandardOutput().data().decode(errors='ignore')
            self.output += output
            self.output_ready.emit(output)

    def _handle_result(self, output: str, success: bool):
        """Handle script execution result"""
        if success:
            print("✅ [VALHALLA] OK → Script finished successfully")
        elif "error" in output.lower() or "failed" in output.lower():
            print(f"❌ [VALHALLA] FAIL → Script error detected")
        else:
            print(f"⚠ [VALHALLA] UNKNOWN → Script execution completed")


# ================= Mark security_guard as called from app =================
_mark_called_from_app()


APP_TITLE = "VALHALLA OPTIMIZER REFORGED"
APP_TAGLINE = "for smoother PC gaming experience"

# Runtime password kept in memory only (set by login)
RUNTIME_PASSWORD = None

# ======================= TOOLS DOWNLOADS DICTIONARY =======================
TOOLS_DOWNLOADS = {
    "nvidia": {
        "name": "NVIDIA App",
        "type": "direct",
        "url": "https://us.download.nvidia.com/nvapp/client/11.0.6.379/NVIDIA_app_v11.0.6.379.exe",
        "file": "NVIDIA_app_v11.0.6.379.exe"
    },

    "hdsentinel": {
        "name": "HDD Sentinel",
        "type": "direct",
        "url": "https://www.harddisksentinel.com/hdsentinel_pro_setup.zip",
        "file": "hdsentinel_pro_setup.zip"
    },

    "ddu": {
        "name": "DDU",
        "type": "direct",
        "url": "https://www.wagnardsoft.com/DDU/download/DDU%20v18.1.4.1_setup.exe",
        "file": "DDU_v18.1.4.1_setup.exe"
    },

    "vcredist_x64": {
        "name": "Visual C++ Runtimes",
        "type": "direct",
        "url": "https://aka.ms/vs/17/release/vc_redist.x64.exe",
        "file": "vc_redist.x64.exe"
    },

    "vcredist_x86": {
        "name": "Visual C++ x86",
        "type": "direct",
        "url": "https://aka.ms/vs/17/release/vc_redist.x86.exe",
        "file": "vc_redist.x86.exe"
    },

    # ===== Asset tools (bundled in assets/assistant) =====
    "dx": {
        "name": "DirectX Web Setup",
        "type": "asset",
        "file": "dxwebsetup.exe"
    },

    "bloatbox": {
        "name": "Bloatbox",
        "type": "asset",
        "file": "bloatbox.zip"
    },

    "geek": {
        "name": "Geek Uninstaller",
        "type": "asset",
        "file": "geek.exe"
    },

    "msi_afterburner": {
        "name": "MSI Afterburner",
        "type": "direct",
        "url": "https://download.msi.com/uti_exe/vga/MSIAfterburnerSetup.zip",
        "file": "MSIAfterburnerSetup.zip"
    },

    "wmo": {
        "name": "Wise Memory Optimizer",
        "type": "asset",
        "file": "WMOSsetup_4.2.2.128.exe"
    },

    "dcontrol": {
        "name": "Defender Control",
        "type": "ticket",
        "file": "DefenderControl.exe"
    },

    "wub": {
        "name": "Windows Update Blocker",
        "type": "ticket",
        "file": "Wub.exe"
    }
}

# ======================= DEBUG LOGGING =======================
def debug_log(msg):
    """Print debug messages with VALHALLA prefix to stdout"""
    print(f"[VALHALLA DEBUG] {msg}", flush=True)


# Map tool key -> card info dict (populated by make_card)
TOOL_CARD_MAP = {}


# Minimal ClickableCard placeholder (used by UI). Emits clicked when pressed.
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame

class ClickableCard(QFrame):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        try:
            self.setCursor(Qt.PointingHandCursor)
        except Exception:
            pass

    def mousePressEvent(self, event):
        try:
            self.clicked.emit()
        except Exception:
            pass
        super().mousePressEvent(event)

# ======================= DIRECT FILE DOWNLOADER =======================
def download_file(url, save_path):
    """Download file from direct URL using requests (Blocking - use only for small files or in threads)"""
    r = requests.get(url, stream=True, timeout=60)
    r.raise_for_status()

    with open(save_path, "wb") as f:
        for chunk in r.iter_content(1024 * 256):
            if chunk:
                f.write(chunk)

class DownloadWorker(QThread):
    """Background downloader with progress reporting to prevent UI freeze"""
    progress = Signal(int)
    finished = Signal(str) # save_path
    error = Signal(str)

    def __init__(self, url: str, save_path: str):
        super().__init__()
        self.url = url
        self.save_path = save_path

    def run(self):
        try:
            r = requests.get(self.url, stream=True, timeout=60)
            r.raise_for_status()
            
            total_size = int(r.headers.get('content-length', 0))
            downloaded = 0
            
            with open(self.save_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 128):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = min(99, int((downloaded / total_size) * 100))
                            self.progress.emit(percent)
            
            self.finished.emit(self.save_path)
        except Exception as e:
            if os.path.exists(self.save_path):
                try: os.remove(self.save_path)
                except: pass
            self.error.emit(str(e))

# ======================= INSTALL FROM ASSETS =======================
def install_from_assets(app_name: str, filename: str, card=None):
    """Copy file from assets/assistant directory to Desktop/VALHALLA_APPS

    If `card` is provided, update its UI state after copy.
    """
    import shutil
    import os

    base_dir = BASE_DIR
    assets_dir = os.path.join(base_dir, "assets", "assistant")

    src = os.path.join(assets_dir, filename)
    if not os.path.exists(src):
        show_ticket_only_dialog(app_name, "Ask for this app in ticket")
        return

    desktop_dir = os.path.join(
        os.path.expanduser("~"),
        "Desktop",
        "VALHALLA_APPS"
    )
    os.makedirs(desktop_dir, exist_ok=True)

    dst = os.path.join(desktop_dir, filename)

    try:
        shutil.copy2(src, dst)
    except Exception:
        show_ticket_only_dialog(app_name, "Ask for this app in ticket")
        return

    # ✅ Update UI card if provided
    if card:
        try:
            card["status"].setText("● DOWNLOADED")
            card["status"].setStyleSheet("color:#00ff99; font-size:11px; font-weight:900;")
            card["pb"].setVisible(False)
            card["btn"].setEnabled(True)
        except Exception:
            pass

    show_valhalla_success(
        app_name,
        "Downloaded successfully\n\nLocation:\nDesktop\\VALHALLA_APPS"
    )

    try:
        os.startfile(dst)
    except:
        pass

# ======================= TICKET-ONLY DIALOG =======================
def show_ticket_only_dialog(app_name: str, filename: str):
    """Show dialog for tools that require support ticket"""
    from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
    from PySide6.QtCore import Qt

    dlg = QDialog()
    dlg.setFixedSize(420, 240)
    dlg.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
    dlg.setAttribute(Qt.WA_TranslucentBackground)

    box = QVBoxLayout(dlg)
    box.setContentsMargins(0, 0, 0, 0)

    container = QLabel()
    container.setStyleSheet("""
        QLabel {
            background-color: #0b0b0b;
            border-radius: 18px;
        }
    """)
    box.addWidget(container)

    lay = QVBoxLayout(container)
    lay.setContentsMargins(28, 24, 28, 22)
    lay.setSpacing(14)

    title = QLabel("VALHALLA")
    title.setAlignment(Qt.AlignCenter)
    title.setStyleSheet("""
        color: white;
        font-size: 18px;
        font-weight: 900;
    """)

    msg = QLabel(
        f"{app_name}\n\n"
        "This tool is not available for direct download.\n"
        "Please ask for this app in your support ticket."
    )
    msg.setAlignment(Qt.AlignCenter)
    msg.setWordWrap(True)
    msg.setStyleSheet("""
        color: rgba(255,255,255,0.85);
        font-size: 12px;
        font-weight: 600;
    """)

    file_lbl = QLabel(filename)
    file_lbl.setAlignment(Qt.AlignCenter)
    file_lbl.setStyleSheet("""
        color: orange;
        font-size: 11px;
        font-weight: 700;
    """)

    ok = QPushButton("OK")
    ok.setFixedHeight(42)
    ok.setCursor(Qt.PointingHandCursor)
    ok.setStyleSheet("""
        QPushButton {
            background-color: #ff8c1a;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 900;
            color: black;
        }
        QPushButton:hover {
            background-color: #ffa94d;
        }
    """)
    ok.clicked.connect(dlg.accept)

    lay.addWidget(title)
    lay.addSpacing(4)
    lay.addWidget(msg)
    lay.addWidget(file_lbl)
    lay.addStretch(1)
    lay.addWidget(ok)

    dlg.exec()

# ======================= SUCCESS DIALOG IN VALHALLA STYLE =======================
def show_valhalla_success(title: str, message: str):
    """Show success message with VALHALLA dark theme"""
    from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
    from PySide6.QtCore import Qt

    dlg = QDialog()
    dlg.setFixedSize(420, 230)
    dlg.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
    dlg.setAttribute(Qt.WA_TranslucentBackground)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(0, 0, 0, 0)

    box = QLabel()
    box.setStyleSheet("""
        QLabel {
            background-color: #0b0b0b;
            border-radius: 18px;
        }
    """)
    lay.addWidget(box)

    v = QVBoxLayout(box)
    v.setContentsMargins(28, 24, 28, 22)
    v.setSpacing(14)

    t = QLabel(title)
    t.setAlignment(Qt.AlignCenter)
    t.setStyleSheet("""
        color: white;
        font-size: 18px;
        font-weight: 900;
    """)

    m = QLabel(message)
    m.setAlignment(Qt.AlignCenter)
    m.setWordWrap(True)
    m.setStyleSheet("""
        color: rgba(255,255,255,0.85);
        font-size: 12px;
        font-weight: 600;
    """)

    ok = QPushButton("OK")
    ok.setFixedHeight(42)
    ok.setCursor(Qt.PointingHandCursor)
    ok.setStyleSheet("""
        QPushButton {
            background-color: #ff8c1a;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 900;
            color: black;
        }
        QPushButton:hover {
            background-color: #ffa94d;
        }
    """)
    ok.clicked.connect(dlg.accept)

    v.addWidget(t)
    v.addWidget(m)
    v.addStretch(1)
    v.addWidget(ok)

    dlg.exec()

# ======================= DIRECT TOOL INSTALLER WITH VERIFICATION =======================
def install_direct_tool(tool: dict):
    """Download and verify direct tools with proper error handling"""
    name = tool.get("name", "Tool")
    url = tool.get("url", "")
    filename = tool.get("file", "")

    if not url or not filename:
        show_ticket_only_dialog(
            name,
            "Configuration error – please use support ticket"
        )
        return

    desktop_dir = os.path.join(
        os.path.expanduser("~"),
        "Desktop",
        "VALHALLA_APPS"
    )
    os.makedirs(desktop_dir, exist_ok=True)

    save_path = os.path.join(desktop_dir, filename)

    try:
        download_file(url, save_path)
    except Exception as e:
        print(f"[VALHALLA] Download error: {e}")
        show_ticket_only_dialog(
            name,
            "Download failed – please use support ticket"
        )
        return

    # ✅ Real verification - check if file exists and has minimum size
    if not os.path.exists(save_path) or os.path.getsize(save_path) < 1024 * 100:
        print(f"[VALHALLA] File verification failed for {filename}")
        show_ticket_only_dialog(
            name,
            "Download failed – please use support ticket"
        )
        return

    # ✅ Success message in VALHALLA style
    show_valhalla_success(
        title=name,
        message=f"Installed successfully\n\nLocation:\n{desktop_dir}"
    )

    # Try to open the downloaded file
    try:
        os.startfile(save_path)
    except:
        pass

def start_direct_download(card, tool):
    """Start a background download for a card and update UI accordingly"""
    import os

    name = tool.get("name")
    url = tool.get("url")
    filename = tool.get("file")

    desktop_dir = os.path.join(
        os.path.expanduser("~"),
        "Desktop",
        "VALHALLA_APPS"
    )
    os.makedirs(desktop_dir, exist_ok=True)

    save_path = os.path.join(desktop_dir, filename)

    # UI state
    try:
        card["status"].setText("● DOWNLOADING")
        card["status"].setStyleSheet("color:white; font-size:11px; font-weight:900;")
        card["pb"].setVisible(True)
        card["pb"].setValue(0)
        card["btn"].setEnabled(False)
    except Exception:
        pass

    # Create and start worker
    worker = DownloadWorker(url, save_path)
    card["worker"] = worker # Prevent GC

    def on_done(path):
        try:
            card["status"].setText("● DOWNLOADED")
            card["status"].setStyleSheet("color:#00ff99; font-size:11px; font-weight:900;")
            card["pb"].setVisible(False)
            card["btn"].setEnabled(True)
            show_valhalla_success(name, "Downloaded successfully to VALHALLA_APPS")
        except Exception:
            pass

    def on_err(err_msg):
        try:
            card["status"].setText("● FAILED")
            card["status"].setStyleSheet("color:red; font-size:11px; font-weight:900;")
            card["pb"].setVisible(False)
            card["btn"].setEnabled(True)
            show_ticket_only_dialog(name, f"Download failed: {err_msg}")
        except Exception:
            pass

    worker.progress.connect(lambda p: card["pb"].setValue(p))
    worker.finished.connect(on_done)
    worker.error.connect(on_err)
    
    worker.start()


# ======================= INSTALL ROUTER (UNIFIED) =======================
def handle_install(key: str):
    """Router function that handles all tool installations based on type"""
    print("🔥 HANDLE_INSTALL CALLED WITH:", key)
    tool = TOOLS_DOWNLOADS.get(key)
    if not tool:
        return

    t = tool.get("type")
    name = tool.get("name", key)
    file = tool.get("file", "")

    if t == "ticket":
        show_ticket_only_dialog(name, file)
        return

    if t == "asset":
        card = TOOL_CARD_MAP.get(key)
        install_from_assets(name, file, card)
        return

    if t == "direct":
        # If a UI card exists for this key, use a direct download for progress
        card = TOOL_CARD_MAP.get(key)
        if card:
            start_direct_download(card, tool)
            return
        # fallback to non-UI direct installer
        install_direct_tool(tool)
        return

# ======================= VERSION ENFORCEMENT =======================
def check_app_version():
    """
    ✅ Check if app version matches server version
    If mismatch: Alert, Log, Redirect to updater
    """
    try:
        # Get local version
        local_ver = "1.0"  # TODO: Read from version.txt or config
        try:
            version_path = os.path.join(BASE_DIR, "..", "..", "update", "version.txt")
            if os.path.exists(version_path):
                with open(version_path, "r", encoding="utf-8") as f:
                    local_ver = f.read().strip()
        except:
            pass

        # Get server version (from KeyAuth or GitHub)
        server_ver = None
        try:
            from keyauth_config import keyauthapp
            info = getattr(keyauthapp, "user_data", {})
            server_ver = info.get("app_version") or "1.0"
        except:
            try:
                r = requests.get("https://api.github.com/repos/YOUR_REPO/releases/latest", timeout=5)
                data = r.json()
                server_ver = data.get("tag_name", "1.0").lstrip("v")
            except:
                pass

        # Version mismatch
        if server_ver and local_ver != server_ver:
            base_dir = BASE_DIR
            
            # Send Discord alert
            try:
                from security_guard import discord_alert
                msg = f"🔄 **Version Mismatch Detected**\n\n**Local:** `{local_ver}`\n**Server:** `{server_ver}`\n\n⚠️ User redirected to updater."
                discord_alert("⚠️ Version Enforcement", msg)
            except:
                pass

            # Try to launch updater
            try:
                updater_path = os.path.join(base_dir, "..", "..", "update", "updater.exe")
                if os.path.exists(updater_path):
                    subprocess.Popen(updater_path)
            except:
                pass

            # Show message and exit
            print(f"⚠️ Version mismatch: local={local_ver}, server={server_ver}")
            sys.exit(0)

    except Exception as e:
        print(f"Version check error: {e}")
        # Continue anyway on error

class ValhallaLiveTerminal(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setWindowTitle("")
        self.resize(860, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #0b0b0b;
                border: 1px solid #3a0000;
                border-radius: 10px;
            }
            QLabel#termTitle {
                color: #ff8c1a;
                font-size: 13px;
                font-weight: bold;
                font-family: Consolas;
                letter-spacing: 1px;
                padding: 4px 8px;
                background: transparent;
            }
            QPushButton#termClose {
                background: transparent;
                color: #555;
                border: none;
                font-size: 16px;
                padding: 2px 8px;
            }
            QPushButton#termClose:hover {
                color: #ff3b3b;
            }
            QTextEdit {
                background: #000000;
                color: #d0d0d0;
                border: none;
                font-family: Consolas;
                font-size: 12px;
                padding: 8px;
                selection-background-color: #5c0000;
            }
            QScrollBar:vertical {
                background: #0d0000; width: 8px; border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #5c0000; border-radius: 4px; min-height: 20px;
            }
            QScrollBar::handle:vertical:hover { background: #8b0000; }
            QLineEdit#termInput {
                background: #0d0000;
                color: #ff8c1a;
                border: none;
                border-top: 1px solid #3a0000;
                font-family: Consolas;
                font-size: 12px;
                padding: 6px 10px;
            }
            QPushButton#termSend {
                background: #1a0000;
                color: #ff8c1a;
                border: none;
                border-left: 1px solid #3a0000;
                border-top: 1px solid #3a0000;
                font-family: Consolas;
                font-size: 12px;
                padding: 6px 16px;
            }
            QPushButton#termSend:hover {
                background: #5c0000;
                color: #ffffff;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Title bar ──
        title_bar = QWidget()
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #3a0000, stop:0.5 #5c0000, stop:1 #2a0000);
                border-radius: 10px 10px 0 0;
            }
        """)
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(12, 0, 8, 0)


        self.title = QLabel("⚡ VALHALLA LIVE TERMINAL")
        self.title.setObjectName("termTitle")

        close_btn = QPushButton("✕")
        close_btn.setObjectName("termClose")
        close_btn.setFixedSize(28, 28)
        close_btn.clicked.connect(self.close)

        tb_layout.addWidget(self.title)
        tb_layout.addStretch()
        tb_layout.addWidget(close_btn)

        # ── Output area ──
        self.output = QTextEdit()
        self.output.setReadOnly(True)

        # ── Input bar ──
        input_bar = QWidget()
        input_bar.setFixedHeight(36)
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(0)

        self.input_field = QLineEdit()
        self.input_field.setObjectName("termInput")
        self.input_field.setPlaceholderText("> type input and press Enter...")
        self.input_field.returnPressed.connect(self._send_input)

        send_btn = QPushButton("Send ⏎")
        send_btn.setObjectName("termSend")
        send_btn.setFixedWidth(80)
        send_btn.clicked.connect(self._send_input)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(send_btn)

        main_layout.addWidget(title_bar)
        main_layout.addWidget(self.output)
        main_layout.addWidget(input_bar)

        # Drag support
        self._drag_pos = None

    def _send_input(self):
        """Write user input to the running QProcess stdin."""
        text = self.input_field.text()
        self.input_field.clear()
        if not text:
            return
        # Echo to terminal
        self.append_line(f"> {text}\n")
        # Send to process
        try:
            data = (text + "\n").encode("utf-8")
            ENGINE.process.write(data)
        except Exception as e:
            self.append_line(f"[INPUT ERROR] {e}\n")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() == Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    # ── Lines that should be hidden from users ──
    _NOISE = None

    @staticmethod
    def _build_noise():
        import re
        return [
            re.compile(r'^\s*REG\s+(ADD|DELETE|QUERY|EXPORT)\s+', re.I),
            re.compile(r'^\s*powershell\s+', re.I),
            re.compile(r'^\s*Set-ItemProperty\b', re.I),
            re.compile(r'^\s*New-ItemProperty\b', re.I),
            re.compile(r'^\s*Remove-ItemProperty\b', re.I),
            re.compile(r'^\s*ECHO\s+', re.I),
            re.compile(r'HKLM\\|HKCU\\|HKEY_', re.I),
            re.compile(r'CurrentControlSet', re.I),
            re.compile(r'\\Device Parameters', re.I),
            re.compile(r'VID_[0-9A-Fa-f]{4}&PID_', re.I),
            re.compile(r'^[A-Za-z]:\\.*\\'),          # raw filesystem paths
            re.compile(r'The operation completed successfully', re.I),
            re.compile(r'unable to find the specified registry key', re.I),
            re.compile(r'^\s*[)\(]\s*$'),              # lone parentheses
            re.compile(r'^\s*/[FfVvTt]\s+'),           # REG flags leftovers
            re.compile(r'^\s*"[A-Z][a-zA-Z]+"\s+/[Tt]\s+'),
            re.compile(r'^\s*1>NUL\s*2>&1', re.I),
            re.compile(r'^\s*2>&1\s*$', re.I),
            re.compile(r'DisablingUSB|Disabling USB idling for USB\\', re.I),
        ]

    def _is_noise(self, line: str) -> bool:
        stripped = line.strip()
        if not stripped:
            return True # Hide empty lines by considering them noise
        if ValhallaLiveTerminal._NOISE is None:
            ValhallaLiveTerminal._NOISE = self._build_noise()
        return any(p.search(stripped) for p in ValhallaLiveTerminal._NOISE)

    def append_line(self, text):
        lines = str(text).split('\n')
        clean = []
        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if not self._is_noise(line_str):
                clean.append(line_str)
        if not clean:
            return
        result = '\n'.join(clean) + '\n'
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(result)
        self.output.moveCursor(QTextCursor.End)
        self.output.ensureCursorVisible()

    def clear_term(self):
        self.output.clear()
        self.output.append("⚡ VALHALLA LIVE EXECUTION TERMINAL")
        self.output.append("═" * 50)
        self.output.append("")

    def closeEvent(self, event):
        event.accept()



def top_win_btn(symbol: str):
    b = QPushButton(symbol)
    b.setCursor(Qt.PointingHandCursor)
    b.setFixedSize(34, 26)
    b.setStyleSheet("""
        QPushButton{
            border:none;
            background:transparent;
            color:rgba(255,255,255,0.85);
            font-size:16px;
            font-weight:700;
        }
        QPushButton:hover{ color:white; }
    """)
    return b


def side_button(text: str, icon_path: str):
    btn = QPushButton(text)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setCheckable(True)
    btn.setFixedHeight(38)

    btn.setIcon(QIcon(icon_path))
    btn.setIconSize(QSize(22, 22))

    btn.setStyleSheet("""
        QPushButton{
            border:none;
            text-align:left;
            padding-left:12px;
            color:rgba(255,255,255,0.78);
            font-size:13px;
            background:transparent;
        }
        QPushButton:hover{
            background:rgba(255,255,255,0.07);
            border-radius:10px;
            color:rgba(255,255,255,0.95);
        }
        QPushButton:checked{
            background:rgba(0,0,0,0.30);
            border-radius:10px;
            margin-top:4px;
            margin-bottom:4px;
            color:white;
            font-weight:650;
        }
    """)
    return btn


def action_btn(text: str):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    b.setFixedHeight(34)
    b.setStyleSheet("""
        QPushButton{
            border:none;
            border-radius:12px;
            background:rgba(0,0,0,0.22);
            border:1px solid rgba(255,255,255,0.08);
            color:white;
            font-size:12px;
            font-weight:650;
        }
        QPushButton:hover{
            background:rgba(255,255,255,0.06);
            border:1px solid rgba(255,255,255,0.14);
        }
        QPushButton:pressed{
            background:rgba(0,0,0,0.35);
        }
        QPushButton:focus{
            outline:none;
            border:1px solid rgba(255,255,255,0.10);
        }
        QPushButton:disabled{
            color:rgba(255,255,255,0.35);
            background:rgba(0,0,0,0.15);
            border:1px solid rgba(255,255,255,0.05);
        }
    """)
    return b


def launch_btn(text="LAUNCH"):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    b.setFixedHeight(52)
    b.setStyleSheet("""
        QPushButton{
            border:1px solid rgba(255,255,255,0.10);
            border-radius:12px;
            background:rgba(0,0,0,0.35);
            color:rgb(220,0,0);
            font-size:18px;
            font-weight:900;
            letter-spacing:1px;
        }
        QPushButton:hover{
            background:rgba(120,0,0,0.55);
            border:1px solid rgba(255,255,255,0.14);
            color:rgb(255,50,50);
        }
        QPushButton:pressed{
            background:rgba(0,0,0,0.55);
        }
        QPushButton:disabled{
            color:rgba(255,255,255,0.30);
            background:rgba(0,0,0,0.18);
            border:1px solid rgba(255,255,255,0.06);
        }
    """)
    return b


def make_page(title: str, subtitle: str = "Soon: PowerShell tweaks will be here ✅"):
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(28, 20, 28, 20)
    lay.setSpacing(8)

    t = QLabel(title)
    t.setStyleSheet("color:white; font-size:22px; font-weight:800;")
    lay.addWidget(t)

    s = QLabel(subtitle)
    s.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
    lay.addWidget(s)

    lay.addStretch(1)
    return w





# ======================= INTERNET PAGE =======================
INTERNET_BTN_STYLE = """
QPushButton{
    background:rgba(0,0,0,0.28);
    border:1px solid rgba(255,255,255,0.10);
    border-radius:14px;
    color:white;
    font-size:13px;
    font-weight:900;
    padding:10px;
    outline:none;
}

QPushButton:hover{
    background:rgba(255,255,255,0.04);
    border:1px solid rgba(255,255,255,0.18);
}

QPushButton:pressed{
    background:rgba(255,255,255,0.08);
}

QPushButton:focus{
    outline:none;
    border:1px solid rgba(255,255,255,0.10);
}
"""


# ======================= GAME CHECKBOX STYLE =======================
GAME_CB_STYLE = """
QCheckBox{
    color:white;
    font-weight:600;
    spacing:8px;
}
QCheckBox::indicator{
    width:18px;
    height:18px;
    border-radius:4px;
}
QCheckBox::indicator:unchecked{
    border:1px solid rgba(255,255,255,0.3);
    background:rgba(0,0,0,0.4);
    border-radius:4px;
}
QCheckBox::indicator:checked{
    background:#00ff88;
    border:1px solid #00ff88;
    border-radius:4px;
}
"""


def run_powershell_script(script_name):
    """Run a PowerShell script from the scripts directory"""
    base_dir = BASE_DIR
    script_path = os.path.join(base_dir, "scripts", script_name)

    if not os.path.exists(script_path):
        print(f"[VALHALLA] ❌ Script not found: {script_name}")
        return

    print(f"[VALHALLA] ▶ Running {script_name} ...")

    cmd = [
        "powershell",
        "-NoExit",
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", script_path
    ]
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        stdin=subprocess.PIPE,
        text=True
    )
    
    out, _ = process.communicate()
    
    if process.returncode == 0:
        print(f"✅ [VALHALLA] OK → {script_name} finished successfully")
    elif "error" in out.lower() or "failed" in out.lower():
        print(f"❌ [VALHALLA] FAIL → {script_name} error detected")
    else:
        print(f"⚠ [VALHALLA] UNKNOWN → {script_name} Exit Code {process.returncode}")


def run_cmd(script_name: str, show_window=False) -> bool:
    base_dir = BASE_DIR
    script_path = os.path.join(base_dir, "scripts", script_name)

    if not os.path.exists(script_path):
        print(f"[VALHALLA] ❌ CMD Script not found: {script_name}")
        return False

    print(f"[VALHALLA] ▶ Running CMD {script_name} ...")

    try:
        if show_window:
            result = subprocess.run(
                script_path,
                shell=True
            )
        else:
            result = subprocess.run(
                script_path,
                shell=True
            )

        if result.returncode == 0:
            print(f"[VALHALLA] ✅ {script_name} finished successfully")
            return True
        else:
            print(f"[VALHALLA] ❌ {script_name} failed (code {result.returncode})")
            return False

    except Exception as e:
        print(f"[VALHALLA] ❌ Error running {script_name}: {e}")
        return False

    except Exception as e:
        print(f"[VALHALLA] ❌ Error running {script_name}: {e}")
        return False


# ======================= CMD CONSOLE WIDGET =======================
class CmdConsole(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #0b0b0b;
                color: #eaeaea;
                font-family: Consolas;
                font-size: 12px;
                border-radius: 8px;
                padding: 10px;
            }
        """)


# ======================= INTERACTIVE PROCESS MIXIN =======================
class InteractiveProcessMixin:
    """Mixin for pages that need QProcess with console output"""
    
    def setup_process(self, loader_widget):
        """Setup QProcess for interactive command execution"""
        self.proc = None # GHOST KILLED
        self.proc.readyRead.connect(self._on_process_output)
        self.proc.finished.connect(lambda: self._on_process_finished(loader_widget))
        self.loader_widget = loader_widget

    def start_interactive_tool(self, script_name: str, args: list = None):
        """Start an interactive tool with console output"""
        if self.console:
            self.console.clear()
        
        if self.loader_widget:
            self.loader_widget.start()
        
        base_dir = BASE_DIR
        script_path = os.path.join(base_dir, "scripts", script_name)
        
        if not os.path.exists(script_path):
            if self.console:
                self.console.insertPlainText(f"[ERROR] Script not found: {script_path}\n")
            return
        
        if args is None:
            args = []
        
        self.proc.start("powershell.exe", ["-NoProfile", "-NoExit", "-ExecutionPolicy", "Bypass", "-File", script_path] + args)

    def _on_process_output(self):
        """Read and display process output in real-time"""
        if self.proc and self.console:
            text = self.proc.readAll().data().decode(errors="ignore")
            text = text.replace("\r\r\n", "\n")
            text = text.replace("\r\n", "\n")
            text = text.replace("\r", "\n")
            self.console.moveCursor(QTextCursor.End)
            self.console.insertPlainText(text)

    def _on_process_finished(self, loader_widget):
        """Handle process completion"""
        if loader_widget:
            loader_widget.stop()
        
        w = self.window()
        if hasattr(w, "toast"):
            w.toast("Process Finished ✅", "success")

    def send_process_option(self, opt: str):
        """Send input to running process"""
        if self.proc and self.proc.state() == QProcess.Running:
            self.proc.write(f"{opt}\n".encode())


# ======================= THIN LOADING BAR =======================
class ThinLoadingBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(3)
        self.setFixedWidth(120)

        self.setStyleSheet("""
            QFrame {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255,255,255,0),
                    stop:0.5 rgba(255,255,255,220),
                    stop:1 rgba(255,255,255,0)
                );
                border-radius: 2px;
            }
        """)

        self._x = -120
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._move)

        self.hide()

    def _move(self):
        parent_width = self.parent().width()
        self._x += 10
        if self._x > parent_width:
            self._x = -120
        self.move(self._x, self.y())

    def start(self):
        self._x = -120
        self.show()
        self._timer.start(30)

    def stop(self):
        self._timer.stop()
        self.hide()


# ======================= POWERSHELL GUI TERMINAL (ENGINE BRIDGE) =======================
class PowerShellGuiTerminal(QDialog):
    """Formerly a standalone QProcess terminal. Now bridges to ENGINE."""
    def __init__(self, script_path: str, parent=None, env=None, force_admin=False):
        super().__init__(parent)
        from core.path_manager import PATHS
        if not os.path.isabs(script_path):
            self.script_path = os.path.join(PATHS.scripts_dir, script_path)
        else:
            self.script_path = script_path
            
        self.setWindowTitle("VALHALLA Script Terminal")
        self.resize(800, 450)
        self.setModal(True)
        
        # Frameless and translucent for styling
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self._drag_pos = None
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Main Frame with styling
        self.frame = QFrame(self)
        self.frame.setStyleSheet("""
            QFrame {
                background: rgba(10, 10, 10, 0.95);
                border-radius: 12px;
                border: 1.5px solid #ff7a18;
            }
        """)
        main_layout.addWidget(self.frame)
        
        layout = QVBoxLayout(self.frame)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Top Bar
        top_bar = QHBoxLayout()
        title_lbl = QLabel("VALHALLA Script Terminal")
        title_lbl.setStyleSheet("color:#ff7a18; font-size:14px; font-weight:bold; border:none; background:transparent;")
        top_bar.addWidget(title_lbl)
        
        top_bar.addStretch()
        
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(28, 28)
        btn_close.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #ff7a18;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover {
                background: rgba(255, 122, 24, 0.2);
                border-radius: 14px;
            }
        """)
        btn_close.clicked.connect(self.close)
        top_bar.addWidget(btn_close)
        
        layout.addLayout(top_bar)
        
        # Console
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("""
            QTextEdit {
                background: #050505;
                color: #d0d0d0;
                font-family: Consolas;
                font-size: 12px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.console)

        # Input Row
        input_row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type command (e.g. 1, 2, Y, N) and press Enter or SEND...")
        self.input.setStyleSheet("""
            QLineEdit {
                background: #111;
                color: white;
                padding: 8px;
                border: 1px solid #333;
                border-radius: 5px;
            }
            QLineEdit:focus {
                border: 1px solid #ff7a18;
            }
        """)
        self.input.returnPressed.connect(self.send_input)
        input_row.addWidget(self.input)

        self.btn_send = QPushButton("SEND")
        self.btn_send.setMinimumHeight(35)
        self.btn_send.setCursor(Qt.PointingHandCursor)
        self.btn_send.setStyleSheet("""
            QPushButton {
                background: rgba(255, 122, 24, 0.2);
                color: #ff7a18;
                border: 1px solid #ff7a18;
                border-radius: 5px;
                font-weight: bold;
                padding: 0 15px;
            }
            QPushButton:hover {
                background: #ff7a18;
                color: black;
            }
        """)
        self.btn_send.clicked.connect(self.send_input)
        input_row.addWidget(self.btn_send)

        layout.addLayout(input_row)

        QTimer.singleShot(100, self.start)
        
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None

    def start(self):
        self.console.clear()
        self.console.append(f"[VALHALLA GUI TERMINAL] Executing: {os.path.basename(self.script_path)}\n")
        
        # We run interactively in this dialog instead of dispatching to ENGINE
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.setInputChannelMode(QProcess.ManagedInputChannel)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.on_finished)

        script_lower = self.script_path.lower()
        if script_lower.endswith(".ps1"):
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", self.script_path]
        elif script_lower.endswith((".cmd", ".bat")):
            cmd = ["cmd", "/c", self.script_path]
        else:
            self.console.append("❌ Unknown file type\n")
            return
            
        self.process.start(cmd[0], cmd[1:])

    def read_output(self):
        data = self.process.readAllStandardOutput().data().decode(errors="ignore")
        
        # ✅ SANITIZE PATHS (Hide user and app dirs)
        from core.path_manager import PATHS
        import re
        
        try:
            # Hide app dir
            data = re.sub(re.escape(PATHS.base_dir).replace("\\\\", "[\\\\/]"), "[APP]", data, flags=re.IGNORECASE)
            # Hide home
            home = os.path.expanduser("~")
            data = re.sub(re.escape(home).replace("\\\\", "[\\\\/]"), "[USER]", data, flags=re.IGNORECASE)
        except:
            data = data.replace(PATHS.base_dir, "[APP]").replace(PATHS.base_dir.replace("\\","/"), "[APP]")

        data = data.replace("\\", "/")

        self.console.moveCursor(QTextCursor.End)
        self.console.insertPlainText(data)

    def send_input(self):
        text = self.input.text().strip()
        if text and hasattr(self, 'process') and self.process.state() == QProcess.Running:
            self.console.append(f"> {text}")
            self.process.write((text + "\r\n").encode())
            self.input.clear()
        elif text:
            self.console.append(f"> ⚠ Process not running - input ignored: {text}")

    def on_finished(self):
        exit_code = self.process.exitCode()
        self.console.append(f"\n✅ Finished with code: {exit_code}\nYou can close this window now.\n")
        
    def closeEvent(self, event):
        if hasattr(self, "process") and self.process and self.process.state() == QProcess.Running:
            try:
                self.process.kill()
                self.process.waitForFinished(1000)
            except Exception:
                pass
        event.accept()

    def _on_output(self):
        pass

    def _on_finish(self):
        self.console.append("\n✅ Finished.\n")


# ======================= NETWORK GAMING DIALOG (ENGINE BRIDGE) =======================
class NetworkGamingDialog(QDialog):
    """Formerly a standalone dialog. Now bridges to ENGINE."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Network Gaming Tweaks")
        self.resize(700, 400)
        self.setModal(True)
        self.setStyleSheet("background:#0b0b0b; color:white;")

        layout = QVBoxLayout(self)
        title = QLabel("Network Gaming Optimizer")
        title.setStyleSheet("font-size:20px; font-weight:bold;")
        layout.addWidget(title)

        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("background:#050505; color:#d0d0d0; font-family:Consolas; font-size:12px;")
        layout.addWidget(self.console)

        btn = QPushButton("Run Network Optimization")
        btn.setStyleSheet("background:#5c0000; color:white; font-weight:bold; padding:10px; border-radius:5px;")
        btn.clicked.connect(self.run_network)
        layout.addWidget(btn)

    def run_network(self):
        self.console.append("[VALHALLA] Running Network Gaming Tweaks...\n")
        from core.command_engine import ENGINE
        try:
            ENGINE.run("VALHALLA_Network_GUI.ps1")
            self.console.append("✅ Dispatched to main ENGINE.\n")
        except Exception as e:
            self.console.append(f"❌ Error: {e}\n")


# ======================= PERFORMANCE DIALOG =======================
class PerformanceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.resize(1000, 650)
        self.setMinimumSize(800, 500)
        self.setModal(True)
        self.setWindowFlags(Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)

        container = QFrame(self)
        container.setStyleSheet("""
            QFrame {
                background-color: #0b0b0b;
                border-radius: 14px;
            }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(container)

        layout = QVBoxLayout(container)

        title = QLabel("Performance Settings")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        layout.addWidget(title)

        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("""
            QTextEdit {
                background-color: #050505;
                color: #eaeaea;
                font-family: Consolas;
                font-size: 12px;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.console)

        btns = QHBoxLayout()
        btns.setSpacing(10)

        for i in range(1, 5):
            btn = QPushButton(f"Option {i}")
            btn.setFixedHeight(38)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(0,0,0,0.35);
                    color: white;
                    border: 1px solid rgba(255,255,255,0.08);
                    border-radius: 6px;
                    font-size: 12px;
                    font-weight: 700;
                }
                QPushButton:hover {
                    background-color: rgba(255,255,255,0.06);
                }
            """)
            btn.clicked.connect(lambda _, x=str(i): self.run_option(x))
            btns.addWidget(btn)

        show_btn = QPushButton("Show Options")
        show_btn.setFixedHeight(34)
        show_btn.setCursor(Qt.PointingHandCursor)
        show_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(120,120,120,0.25);
                color: white;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.08);
            }
        """)
        show_btn.clicked.connect(self.show_options)
        layout.addWidget(show_btn)

        layout.addLayout(btns)

        self.proc = None # GHOST KILLED
        self.proc.readyReadStandardOutput.connect(self._on_stdout)
        self.proc.readyReadStandardError.connect(self._on_stderr)

    def run_option(self, option):
        self.console.clear()
        self.console.append(f"[VALHALLA] Running option {option}\n")
        from core.command_engine import ENGINE
        try:
            ENGINE.run("GamingOptimizer.ps1", extra_args=[option])
            self.console.append("✅ Sent to Main Engine.\n")
        except Exception as e:
            self.console.append(f"❌ Error: {e}\n")

    def show_options(self):
        self.console.clear()
        self.console.append('[VALHALLA] Showing available options...\n')

        base_dir = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(base_dir, 'scripts', 'GamingOptimizer.ps1')

        self.proc.start(
            'powershell.exe',
            [
                '-NoProfile',
                '-ExecutionPolicy', 'Bypass',
                '-File', script,
                'help'
            ]
        )

    def _on_stdout(self):
        text = self.proc.readAllStandardOutput().data().decode(errors="ignore")
        text = text.replace("\r\r\n", "\n")
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")
        
        for line in text.split("\n"):
            if line.strip():
                self.console.append(line)

    def _on_stderr(self):
        text = self.proc.readAllStandardError().data().decode(errors="ignore")
        text = text.replace("\r\r\n", "\n")
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")
        
        for line in text.split("\n"):
            if line.strip():
                self.console.append(line)


# ======================= SUPER OPTIMIZE DIALOG =======================
class SuperOptimizeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("VALHALLA Super Optimize")
        self.resize(1020, 600)
        self.setMinimumSize(820, 460)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._drag_pos = None

        main = QVBoxLayout(self)
        main.setContentsMargins(14, 14, 14, 14)

        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                background:rgba(0,0,0,0.95);
                border-radius:18px;
                border:1px solid rgba(255,255,255,0.12);
            }
        """)
        main.addWidget(frame)

        lay = QVBoxLayout(frame)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        top_bar = QHBoxLayout()
        title = QLabel("VALHALLA Super Optimize")
        title.setStyleSheet("color:white; font-size:20px; font-weight:900;")
        top_bar.addWidget(title)
        top_bar.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; color: #ff7a18; font-weight: bold; font-size: 16px; border: none; }
            QPushButton:hover { background: rgba(255,122,24,0.2); border-radius: 14px; }
        """)
        close_btn.clicked.connect(self.close)
        top_bar.addWidget(close_btn)
        
        lay.addLayout(top_bar)

        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("""
            QTextEdit{
                background:black;
                color:white;
                font-family:Consolas;
                font-size:12px;
                border-radius:12px;
                padding:12px;
            }
        """)
        lay.addWidget(self.console, 1)

        btns = QHBoxLayout()
        btns.setSpacing(12)

        for i in range(1, 5):
            b = QPushButton(f"Option {i}")
            b.setFixedHeight(36)
            b.setStyleSheet("""
                QPushButton{
                    border-radius:10px;
                    background:rgba(0,0,0,0.45);
                    border:1px solid rgba(255,255,255,0.12);
                    color:white;
                    font-weight:800;
                }
                QPushButton:hover{
                    background:rgba(255,255,255,0.08);
                }
            """)
            b.clicked.connect(lambda _, x=i: self.run_option(x))
            btns.addWidget(b)

        lay.addLayout(btns)

        # ===== Input Box =====
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type option number or path here and press Enter...")
        self.input.setStyleSheet("""
            QLineEdit{
                background:black;
                color:white;
                border-radius:10px;
                padding:10px;
                font-family:Consolas;
                font-size:12px;
                border:1px solid rgba(255,255,255,0.12);
            }
            QLineEdit:focus{
                border:1px solid rgba(255,255,255,0.35);
            }
        """)
        self.input.returnPressed.connect(self.send_input)
        lay.addWidget(self.input)

        btn_enter = QPushButton("↵ Enter / Continue")
        btn_enter.setCursor(Qt.PointingHandCursor)
        btn_enter.setFixedHeight(36)
        btn_enter.setStyleSheet("""
            QPushButton{
                border-radius:10px;
                background:#ff7a18;
                color:black;
                font-weight:900;
            }
            QPushButton:hover{
                background:white;
            }
        """)
        btn_enter.clicked.connect(self.send_enter)
        lay.addWidget(btn_enter)

        self.proc = None # GHOST KILLED

        self.print_menu()

    def print_menu(self):
        self.console.clear()
        self.console.append("=" * 40)
        self.console.append(" VALHALLA Super Optimize")
        self.console.append("=" * 40)
        self.console.append("")
        self.console.append("Choose an option below:")
        self.console.append("Option 1 - Game to Graphics")
        self.console.append("Option 2 - Game to Priority")
        self.console.append("Option 3 - Pick Running App (ALL) ")
        self.console.append("Option 4 - AUTO Detect Games")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if hasattr(self, "_drag_pos") and self._drag_pos and event.buttons() == Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def keyPressEvent(self, event):
        """Prevent Enter/Return from closing the dialog (default QDialog behavior)."""
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            # Route Enter to the input field instead of closing
            self.send_enter()
            return
        super().keyPressEvent(event)

    def _get_script_path(self):
        from core.path_manager import PATHS
        return os.path.join(PATHS.scripts_dir, "super optmize.ps1")

    def run_option(self, opt):
        """Start super optmize.ps1 in this dialog's own QProcess, send option as stdin."""
        # Kill any running process first
        if getattr(self, "proc", None) and self.proc.state() == QProcess.Running:
            self.proc.kill()
            self.proc.waitForFinished(1000)

        script = self._get_script_path()
        if not os.path.exists(script):
            self.console.append(f"❌ Script not found: {script}")
            return

        self.console.append(f"\n▶ Launching Option {opt} ...\n")

        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self._on_output)
        self.proc.finished.connect(self._on_finished)

        # Run PowerShell with the script
        self.proc.start("powershell.exe", [
            "-NoProfile", "-ExecutionPolicy", "Bypass",
            "-File", script
        ])

        if not self.proc.waitForStarted(3000):
            self.console.append("❌ Failed to start PowerShell process.")
            return

        # Send the chosen option as the first input (answer the menu prompt)
        QTimer.singleShot(800, lambda: self._send_choice(str(opt)))
        # After sending choice, activate input for user to type next selection
        QTimer.singleShot(1200, self._set_input_active)

    def _send_choice(self, text):
        """Send the menu choice to the running process."""
        if getattr(self, "proc", None) and self.proc.state() == QProcess.Running:
            self.console.append(f"> {text}")
            self.proc.write((text + "\n").encode())

    def _on_output(self):
        """Read stdout/stderr and display in console."""
        raw = self.proc.readAllStandardOutput().data().decode(errors="ignore")
        raw = raw.replace("\r\r\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
        for line in raw.split("\n"):
            stripped = line.strip()
            if stripped:
                self.console.append(stripped)
        # scroll to bottom
        sb = self.console.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _set_input_active(self):
        """Highlight input box in orange to signal the script is waiting for user input."""
        self.input.setPlaceholderText("⬆ Script is waiting — type number from list above and press Enter")
        self.input.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 122, 24, 0.12);
                color: white;
                border-radius: 10px;
                padding: 10px;
                font-family: Consolas;
                font-size: 12px;
                border: 2px solid #ff7a18;
            }
            QLineEdit:focus {
                border: 2px solid #ffaa55;
                background: rgba(255, 122, 24, 0.20);
            }
        """)
        self.input.setFocus()

    def _set_input_idle(self):
        """Restore input box to default style when process is done."""
        self.input.setPlaceholderText("Type option number or path here and press Enter...")
        self.input.setStyleSheet("""
            QLineEdit {
                background: black;
                color: white;
                border-radius: 10px;
                padding: 10px;
                font-family: Consolas;
                font-size: 12px;
                border: 1px solid rgba(255,255,255,0.12);
            }
            QLineEdit:focus {
                border: 1px solid rgba(255,255,255,0.35);
            }
        """)

    def _on_finished(self, exit_code, exit_status):
        self.console.append(f"\n{'=' * 40}")
        self.console.append(f"✅ Done (exit={exit_code})")
        self.console.append(f"{'=' * 40}\n")
        self._set_input_idle()

    def send_input(self):
        """Send typed text to the running process."""
        if getattr(self, "proc", None) is None or self.proc.state() != QProcess.Running:
            self.console.append("⚠️ No process running. Click an Option button first.")
            return
        text = self.input.text().strip()
        if not text:
            return
        self.console.append(f"> {text}")
        self.proc.write((text + "\n").encode())
        self.input.clear()

    def send_enter(self):
        """Smart Enter: sends text if input has content, otherwise sends bare Enter."""
        if getattr(self, "proc", None) is None or self.proc.state() != QProcess.Running:
            self.console.append("⚠️ No process running. Click an Option button first.")
            return
        text = self.input.text().strip()
        if text:
            # Has text: send it as a full line
            self.console.append(f"> {text}")
            self.proc.write((text + "\n").encode())
            self.input.clear()
        else:
            # Empty: just send Enter (e.g. to bypass "Press any key")
            self.proc.write(b"\n")
            self.console.append("> [ENTER]")



# ======================= VRR DIALOG =======================
_DLG_STYLE = """
    QDialog {
        background:#0b0b0b;
        border:1px solid #3a0000;
        border-radius:10px;
    }
    QLabel#dlgTitle {
        color:#ffffff;
        font-size:13px;
        font-weight:bold;
        font-family:Consolas, monospace;
        letter-spacing:1px;
        padding:4px 8px;
    }
    QTextEdit {
        background:#000000;
        color:#d0d0d0;
        border:none;
        font-family:Consolas, monospace;
        font-size:12px;
        padding:8px;
        selection-background-color:#5c0000;
    }
    QScrollBar:vertical {
        background:#111; width:8px; border-radius:4px;
    }
    QScrollBar::handle:vertical {
        background:#3a0000; border-radius:4px; min-height:20px;
    }
    QPushButton#dlgClose {
        background:transparent;
        color:#555;
        border:none;
        font-size:16px;
        padding:2px 8px;
    }
    QPushButton#dlgClose:hover { color:#ff3b3b; }
"""

_ACTION_BTN_STYLE = """
    QPushButton {
        background:#1a0000;
        color:#e0e0e0;
        border:1px solid #5c0000;
        border-radius:0px;
        font-family:Consolas, monospace;
        font-size:12px;
        font-weight:bold;
        padding:12px 0;
    }
    QPushButton:hover {
        background:#5c0000;
        color:#ffffff;
        border-color:#ff8c1a;
    }
    QPushButton:pressed { background:#3a0000; }
"""

def _make_dlg_titlebar(dlg, title_text, icon="⚡"):
    bar = QWidget()
    bar.setFixedHeight(40)
    bar.setStyleSheet("""
        QWidget {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #3a0000, stop:0.5 #5c0000, stop:1 #2a0000);
            border-radius:10px 10px 0 0;
        }
    """)
    lay = QHBoxLayout(bar)
    lay.setContentsMargins(14, 0, 8, 0)

    icon_lbl = QLabel(icon)
    icon_lbl.setStyleSheet("color:#ff8c1a; font-size:14px; background:transparent;")

    lbl = QLabel(f"  {title_text}")
    lbl.setObjectName("dlgTitle")
    lbl.setStyleSheet("background:transparent; color:#fff; font-size:13px; font-weight:bold; font-family:Consolas; letter-spacing:1px;")

    close_btn = QPushButton("✕")
    close_btn.setObjectName("dlgClose")
    close_btn.setFixedSize(28, 28)
    close_btn.clicked.connect(dlg.close)
    close_btn.setStyleSheet("background:transparent; color:#666; border:none; font-size:15px; padding:0;")
    close_btn.enterEvent = lambda e: close_btn.setStyleSheet("background:transparent; color:#ff3b3b; border:none; font-size:15px; padding:0;")
    close_btn.leaveEvent = lambda e: close_btn.setStyleSheet("background:transparent; color:#666; border:none; font-size:15px; padding:0;")

    lay.addWidget(icon_lbl)
    lay.addWidget(lbl)
    lay.addStretch()
    lay.addWidget(close_btn)
    return bar



class VRRDialog(QDialog):
    """Frameless self-contained VRR terminal with Disable/Enable buttons."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.resize(620, 420)
        self.setStyleSheet(_DLG_STYLE)

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        main_lay.addWidget(_make_dlg_titlebar(self, "⚡ VRR Toggle"))

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.append("⚡ VALHALLA VRR CONTROL")
        self.output.append("═" * 44)
        self.output.append("\nClick Disable or Enable to apply the setting.\n")
        main_lay.addWidget(self.output)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(1)

        btn_dis = QPushButton("✖  Disable VRR")
        btn_en  = QPushButton("✔  Enable VRR")
        for b in (btn_dis, btn_en):
            b.setStyleSheet(_ACTION_BTN_STYLE)
        btn_dis.clicked.connect(lambda: self._run("disable"))
        btn_en.clicked.connect(lambda:  self._run("enable"))
        btn_row.addWidget(btn_dis)
        btn_row.addWidget(btn_en)

        bot = QWidget()
        bot.setStyleSheet("background:#0d0000; border-top:1px solid #3a0000;")
        bot.setLayout(btn_row)
        bot.setFixedHeight(52)
        main_lay.addWidget(bot)

        # Drag
        self._drag_pos = None
        ENGINE.output.connect(self._on_output)
        ENGINE.finished.connect(self._on_done)

    def _run(self, mode):
        self.output.append(f"\n[VALHALLA] Starting VRR {mode}...\n")
        try:
            ENGINE.run("vrr_toggle", extra_args=[mode])
        except Exception as e:
            self.output.append(f"[ERROR] {e}\n")

    def _on_output(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text)
        self.output.moveCursor(QTextCursor.End)

    def _on_done(self, key, code):
        if key == "vrr_toggle":
            msg = "[VALHALLA] OK \u2192 VRR operation finished successfully" if code == 0 else f"[WARN] exited code {code}"
            self.output.append(f"\n\u2705 {msg}\n")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None

    def closeEvent(self, event):
        try: ENGINE.output.disconnect(self._on_output)
        except: pass
        try: ENGINE.finished.disconnect(self._on_done)
        except: pass
        event.accept()


class NetworkGamingDialog(QDialog):
    """Frameless Network Gaming options dialog with output terminal."""
    _MODES = [
        ("1  \u2014 Apply Gaming Tweak",    "optimize"),
        ("2  \u2014 Restore Default Settings", "reset"),
        ("3  \u2014 Backup Network Settings",  "gaming"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.resize(640, 460)
        self.setStyleSheet(_DLG_STYLE)

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        main_lay.addWidget(_make_dlg_titlebar(self, "⚡ VALHALLA Network Gaming Tool"))

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.append("⚡ VALHALLA TCP / Network Gaming Tool")
        self.output.append("═" * 44)
        self.output.append("\nChoose an option below:")
        for label, _ in self._MODES:
            self.output.append(f"  \u2022 {label}")
        self.output.append("")
        main_lay.addWidget(self.output)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(1)

        for label, mode in self._MODES:
            short = label.split("\u2014")[0].strip()
            btn = QPushButton(short)
            btn.setStyleSheet(_ACTION_BTN_STYLE)
            btn.clicked.connect(lambda checked=False, m=mode: self._run(m))
            btn_row.addWidget(btn)

        bot = QWidget()
        bot.setStyleSheet("background:#0d0000; border-top:1px solid #3a0000;")
        bot.setLayout(btn_row)
        bot.setFixedHeight(52)
        main_lay.addWidget(bot)

        self._drag_pos = None
        ENGINE.output.connect(self._on_output)
        ENGINE.finished.connect(self._on_done)

    def _run(self, mode):
        self.output.append(f"\n[VALHALLA] Running mode: {mode}...\n")
        try:
            ENGINE.run("valhalla_network_gui", extra_args=["-Mode", mode])
        except Exception as e:
            self.output.append(f"[ERROR] {e}\n")

    def _on_output(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text)
        self.output.moveCursor(QTextCursor.End)

    def _on_done(self, key, code):
        if "network" in key.lower():
            msg = "Network tweak applied successfully." if code == 0 else f"Exited code {code}"
            self.output.append(f"\n\u2705 {msg}\n")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None

    def closeEvent(self, event):
        try: ENGINE.output.disconnect(self._on_output)
        except: pass
        try: ENGINE.finished.disconnect(self._on_done)
        except: pass
        event.accept()


# ======================= INTERNET PAGE =======================
class InternetPage(QWidget):
    run_requested = Signal(str)
    run_with_args  = Signal(str, list)   # key, extra_args

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(10)

        # ================= CONTAINER FRAME =================
        container = QFrame()
        container.setObjectName("valhallaFrame")
        container.setStyleSheet("""
        QFrame#valhallaFrame{
            background-color: #0b0b0b;
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.06);
        }
        QFrame#valhallaFrame:hover{
            border: 1px solid rgba(255,255,255,0.15);
        }
        """)

        frame_layout = QVBoxLayout(container)
        frame_layout.setContentsMargins(20, 20, 20, 20)
        frame_layout.setSpacing(10)

        # ================= CONTENT =================
        title = QLabel("Internet Optimize")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        frame_layout.addWidget(title)

        desc = QLabel(
            "This will optimize your Ethernet or Wi-Fi connection, refresh DNS, "
            "and improve network responsiveness."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        frame_layout.addWidget(desc)

        frame_layout.addSpacing(10)

        self.btn_wifi = QPushButton("WiFi Optimizer")
        self.btn_eth = QPushButton("Ethernet + USB Optimizer")
        self.btn_clean = QPushButton("VAL Cleaner")
        self.btn_vrr = QPushButton("VRR Toggle")
        self.btn_network_gaming = QPushButton("VALHALLA Network Gaming Tweak")

        # Apply shared style to all internet buttons
        for btn in [self.btn_wifi, self.btn_eth, self.btn_clean, self.btn_vrr, self.btn_network_gaming]:
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(INTERNET_BTN_STYLE)

        frame_layout.addWidget(self.btn_wifi)
        frame_layout.addWidget(self.btn_eth)
        frame_layout.addWidget(self.btn_clean)
        frame_layout.addWidget(self.btn_vrr)

        # ================= VALHALLA Network Gaming Tweak =================
        self.btn_network_gaming.clicked.connect(self.on_network_gaming_clicked)

        frame_layout.addWidget(self.btn_network_gaming)

        frame_layout.addSpacing(14)

        # ================= Loading Line Animation =================
        self.loader = ThinLoadingBar(self)
        frame_layout.addWidget(self.loader)

        frame_layout.addSpacing(14)

        # ================= Loader Frame =================
        self.loader_frame = QFrame()
        self.loader_frame.setVisible(False)
        self.loader_frame.setStyleSheet("""
            QFrame{
                border-radius:12px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        lf = QVBoxLayout(self.loader_frame)
        lf.setContentsMargins(14, 12, 14, 12)
        lf.setSpacing(8)

        self.loader_label = QLabel("Please wait until the process is done...")
        self.loader_label.setStyleSheet("color:rgba(255,255,255,0.85); font-size:12px; font-weight:650;")
        lf.addWidget(self.loader_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setFixedHeight(10)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar{
                border:none;
                border-radius:6px;
                background:rgba(255,255,255,0.12);
            }
            QProgressBar::chunk{
                border-radius:6px;
                background:rgba(255,255,255,0.55);
            }
        """)
        lf.addWidget(self.progress)

        frame_layout.addWidget(self.loader_frame)
        frame_layout.addStretch(1)

        # ================= ADD CONTAINER TO MAIN LAYOUT =================
        lay.addWidget(container)

        

        # ================= Button Connections =================
        self.btn_wifi.clicked.connect(self.on_wifi_clicked)
        self.btn_eth.clicked.connect(self.on_eth_clicked)
        self.btn_clean.clicked.connect(self.on_clean_clicked)
        self.btn_vrr.clicked.connect(self.on_vrr_clicked)

    def _finish(self, ok: bool):
        self.loader.stop()

        w = self.window()
        if hasattr(w, "toast"):
            w.toast(
                "WiFi Optimized Successfully 📶" if ok else "WiFi Optimization Failed ❌",
                "success" if ok else "error"
            )

    def _show_confirm_run(self, icon_title, desc, script_key):
        """Shared frameless confirmation dialog for simple scripts."""
        dlg = QDialog(self)
        dlg.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        dlg.setFixedSize(420, 190)
        dlg.setStyleSheet(_DLG_STYLE + """
            QPushButton#run_btn {
                background:#1e0a2a; color:#c8b0ff;
                border:1px solid #5a2a8a; border-radius:8px;
                font-family:Consolas; font-size:12px; padding:10px 0;
            }
            QPushButton#run_btn:hover { background:#2e1a4a; border-color:#9a6af7; }
            QPushButton#cancel_btn2 {
                background:transparent; color:#444;
                border:1px solid #333; border-radius:8px;
                font-family:Consolas; font-size:12px; padding:10px 0;
            }
            QPushButton#cancel_btn2:hover { color:#888; border-color:#555; }
        """)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(_make_dlg_titlebar(dlg, icon_title))
        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(16, 12, 16, 16)
        bl.setSpacing(10)
        lbl = QLabel(desc)
        lbl.setStyleSheet("color:#888; font-size:11px; font-family:Consolas;")
        lbl.setWordWrap(True)
        btn_row = QHBoxLayout()
        btn_run = QPushButton("⚡ Run")
        btn_run.setObjectName("run_btn")
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("cancel_btn2")
        btn_row.addWidget(btn_run)
        btn_row.addWidget(btn_cancel)
        btn_run.clicked.connect(lambda: (dlg.accept(), self.run_requested.emit(script_key)))
        btn_cancel.clicked.connect(dlg.reject)
        bl.addWidget(lbl)
        bl.addLayout(btn_row)
        lay.addWidget(body)
        dlg.exec()

    def on_wifi_clicked(self):
        self._show_confirm_run(
            "⚡ WiFi Optimizer",
            "Optimize your Wi-Fi connection, flush DNS,\nand improve network responsiveness.",
            "wifi_optimizer"
        )

    def on_eth_clicked(self):
        self._show_confirm_run(
            "⚡ Ethernet + USB Optimizer",
            "Disable USB selective suspend on all hubs,\nand tune Ethernet adapter settings for low latency.",
            "ethernet_usb_optimizer"
        )

    def on_clean_clicked(self):
        """Show VAL Cleaner option picker — passes choice as bat argument."""
        dlg = QDialog(self)
        dlg.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        dlg.setFixedSize(460, 320)
        dlg.setStyleSheet(_DLG_STYLE)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(_make_dlg_titlebar(dlg, "⚡ VAL Cleaner — Choose Operation"))
        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(14, 10, 14, 14)
        bl.setSpacing(6)
        options = [
            ("1", "Create Restore Point Only"),
            ("2", "Disable VRR  (Stability)"),
            ("3", "Enable VRR  (Smoothness / FreeSync)"),
            ("4", "Disable USB Idling  (Latency Fix)"),
            ("5", "Privacy + Debloat + Transparency OFF"),
            ("9", "Apply ALL  (Restore + VRR OFF + USB + Privacy)"),
        ]
        btn_style = """
            QPushButton {
                background:#16162a; color:#c8c8ff;
                border:1px solid #2a2a4a; border-radius:6px;
                font-family:Consolas; font-size:11px;
                padding:8px 12px; text-align:left;
            }
            QPushButton:hover { background:#222244; border-color:#7c6af7; color:#fff; }
        """
        for num, label in options:
            btn = QPushButton(f"  {num}.  {label}")
            btn.setStyleSheet(btn_style)
            btn.clicked.connect(lambda checked=False, n=num: (
                dlg.accept(),
                self.run_with_args.emit("val_cleaner", [n])
            ))
            bl.addWidget(btn)
        lay.addWidget(body)
        dlg.exec()

    def on_vrr_clicked(self):
        dlg = VRRDialog(self)
        dlg.show()

    def on_network_gaming_clicked(self):
        dlg = NetworkGamingDialog(self)
        dlg.show()


    def on_script_done(self, message: str):
        self.set_busy(False)

        w = self.window()
        if hasattr(w, "toast"):
            w.toast(message, "success")

    def set_busy(self, *args, **kwargs):
        return

    def run_network(self, mode):
        self.console.clear()
        self.console.append("[VALHALLA] Network tweak started...\n")
        self.loader.start()
        from core.command_engine import ENGINE
        try:
            ENGINE.run("VALHALLA_Network_GUI.ps1", extra_args=[mode])
        except Exception as e:
            from core.logger import log
            log(f"run_network error: {e}", "ERROR")

    def _on_network_output(self):
        """Handle network process output"""
        if hasattr(self, 'console') and self.proc:
            text = self.proc.readAll().data().decode(errors="ignore")
            text = text.replace("\r\r\n", "\n")
            text = text.replace("\r\n", "\n")
            text = text.replace("\r", "\n")
            self.console.moveCursor(QTextCursor.End)
            self.console.insertPlainText(text)

    def _on_network_finished(self):
        """Handle network process completion"""
        if hasattr(self, 'loader'):
            self.loader.stop()
        w = self.window()
        if hasattr(w, "toast"):
            w.toast("Network operation completed ✅", "success")

    def run_hdd(self, option):
        """Run HDD optimization with specified option"""
        self.console.append(f"\n▶ Running HDD Option {option}...\n")
        self.loader.start()

        base_dir = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(base_dir, "scripts", "hdd_gui.ps1")

        self.proc.start(
            "powershell.exe",
            [
                "-NoProfile",
                "-NoExit",
                "-ExecutionPolicy", "Bypass",
                "-File", script,
                option
            ]
        )


class HDDOptimizeDialog(QDialog):
    """Frameless HDD Optimization dialog with output terminal."""
    _MODES = [
        ("2 \u2014 Disable Indexing", "index"),
        ("3 \u2014 Optimize & Defrag", "defrag"),
        ("4 \u2014 DMA Check", "dma"),
        ("5 \u2014 Cache Tweaks", "cache"),
        ("9 \u2014 Apply ALL", "all"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.resize(680, 480)
        self.setStyleSheet(_DLG_STYLE)

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        main_lay.addWidget(_make_dlg_titlebar(self, "⚡ VALHALLA HDD Optimizer"))

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.append("⚡ VALHALLA HDD Optimizer Tool")
        self.output.append("═" * 44)
        self.output.append("\nChoose an option below:")
        for label, _ in self._MODES:
            self.output.append(f"  \u2022 {label}")
        self.output.append("")
        main_lay.addWidget(self.output)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(1)

        for label, mode in self._MODES:
            short = label.split("\u2014")[0].strip()
            btn = QPushButton(short)
            btn.setStyleSheet(_ACTION_BTN_STYLE)
            btn.clicked.connect(lambda checked=False, m=mode: self._run(m))
            btn_row.addWidget(btn)

        bot = QWidget()
        bot.setStyleSheet("background:#0d0000; border-top:1px solid #3a0000;")
        bot.setLayout(btn_row)
        bot.setFixedHeight(52)
        main_lay.addWidget(bot)

        self._drag_pos = None
        from core.command_engine import ENGINE
        ENGINE.output.connect(self._on_output)
        ENGINE.finished.connect(self._on_done)

    def _run(self, mode):
        from core.command_engine import ENGINE
        from PySide6.QtWidgets import QInputDialog
        import string, os

        drive_letter = ""
        if mode in ["index", "defrag", "all"]:
            # Detect real fixed drives via os.path.exists on every letter
            drives = []
            for letter in string.ascii_uppercase:
                path = f"{letter}:\\"
                if os.path.exists(path):
                    drives.append(letter)
            if not drives:
                drives = ["C", "D"]

            dlg = ValhallaInputDialog("Select Drive", "Choose drive to optimize:", drives, self)
            if dlg.exec() != QDialog.Accepted:
                return
            drive = dlg.get_selected()
            if not drive:
                return
            drive_letter = drive.replace(":\\", "").replace(":", "").strip()
            self.output.append(f"\n[VALHALLA] Running HDD mode: {mode} on drive {drive_letter}:\\ ...\n")
            args = ["-mode", mode, "-driveLetter", drive_letter]
        else:
            self.output.append(f"\n[VALHALLA] Running HDD mode: {mode}...\n")
            args = ["-mode", mode]

        try:
            ENGINE.run("hdd_optimize", extra_args=args)
        except Exception as e:
            self.output.append(f"[ERROR] {e}\n")

    def _on_output(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text)
        self.output.moveCursor(QTextCursor.End)

    def _on_done(self, key, code):
        if "hdd" in key.lower():
            msg = "HDD tweak applied successfully." if code == 0 else f"Exited code {code}"
            self.output.append(f"\n\u2705 {msg}\n")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None

    def closeEvent(self, event):
        from core.command_engine import ENGINE
        try: ENGINE.output.disconnect(self._on_output)
        except: pass
        try: ENGINE.finished.disconnect(self._on_done)
        except: pass
        event.accept()


class SSDOptimizeDialog(QDialog):
    """Frameless SSD Optimization dialog with output terminal."""
    _MODES = [
        ("1 \u2014 Run TRIM (All Drives)", "trim"),
        ("2 \u2014 Check Health / TRIM Status", "health"),
        ("3 \u2014 All SSD Tweaks", "all"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.resize(640, 460)
        self.setStyleSheet(_DLG_STYLE)

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        main_lay.addWidget(_make_dlg_titlebar(self, "⚡ VALHALLA SSD Optimizer"))

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.append("⚡ VALHALLA SSD Optimizer Tool")
        self.output.append("═" * 44)
        self.output.append("\nChoose an option below:")
        for label, _ in self._MODES:
            self.output.append(f"  \u2022 {label}")
        self.output.append("")
        main_lay.addWidget(self.output)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(1)

        for label, mode in self._MODES:
            short = label.split("\u2014")[0].strip()
            btn = QPushButton(short)
            btn.setStyleSheet(_ACTION_BTN_STYLE)
            btn.clicked.connect(lambda checked=False, m=mode: self._run(m))
            btn_row.addWidget(btn)

        bot = QWidget()
        bot.setStyleSheet("background:#0d0000; border-top:1px solid #3a0000;")
        bot.setLayout(btn_row)
        bot.setFixedHeight(52)
        main_lay.addWidget(bot)

        self._drag_pos = None
        from core.command_engine import ENGINE
        ENGINE.output.connect(self._on_output)
        ENGINE.finished.connect(self._on_done)

    def _run(self, mode):
        self.output.append(f"\n[VALHALLA] Running SSD mode: {mode}...\n")
        from core.command_engine import ENGINE
        try:
            ENGINE.run("ssd_optimize", extra_args=["-mode", mode])
        except Exception as e:
            self.output.append(f"[ERROR] {e}\n")

    def _on_output(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text)
        self.output.moveCursor(QTextCursor.End)

    def _on_done(self, key, code):
        if "ssd" in key.lower():
            msg = "SSD tweak applied successfully." if code == 0 else f"Exited code {code}"
            self.output.append(f"\n\u2705 {msg}\n")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None

    def closeEvent(self, event):
        from core.command_engine import ENGINE
        try: ENGINE.output.disconnect(self._on_output)
        except: pass
        try: ENGINE.finished.disconnect(self._on_done)
        except: pass
        event.accept()

# ======================= HARD PAGE =======================
class HardPage(QWidget):
    run_requested = Signal(str)
    toast_requested = Signal(str, str)  # (message, kind)

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(10)

        title = QLabel("Hard Optimize")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        lay.addWidget(title)

        desc = QLabel(
            "This will reduce disk usage, make your drive faster, and stop unnecessary "
            "background processes so your game can load and run smoother."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        tip = QLabel("Tip: Keep 15–20% of your drive space free for better performance.")
        tip.setStyleSheet("color:rgba(255,255,255,0.90); font-size:12px; font-weight:750;")
        lay.addWidget(tip)

        lay.addSpacing(14)

        self.btn_hdd = action_btn("HDD Optimize")
        self.btn_ssd = action_btn("SSD Optimize")
        self.btn_hdd.setFixedHeight(48)
        self.btn_ssd.setFixedHeight(48)

        lay.addWidget(self.btn_hdd)
        lay.addWidget(self.btn_ssd)

        # ================= Game Mode Checkboxes =================
        game_mode_row = QHBoxLayout()
        game_mode_row.setSpacing(18)

        chk_gm_on = QCheckBox("Game Mode ON")
        chk_gm_off = QCheckBox("Game Mode OFF")

        for chk in (chk_gm_on, chk_gm_off):
            chk.setCursor(Qt.PointingHandCursor)
            chk.setStyleSheet(GAME_CB_STYLE)

        # الحالة الافتراضية
        chk_gm_off.setChecked(True)

        def on_gm_on_checked(state):
            if state:
                print("[VALHALLA] 🎮 Game Mode ON selected")
                chk_gm_off.blockSignals(True)
                chk_gm_off.setChecked(False)
                chk_gm_off.blockSignals(False)
                # Show toast immediately, then run script in background
                self.toast_requested.emit("Game Mode Enabled 🎮", "success")
                threading.Thread(target=run_powershell_script, args=("gamemode_on.ps1",), daemon=True).start()

        def on_gm_off_checked(state):
            if state:
                print("[VALHALLA] ❌ Game Mode OFF selected")
                chk_gm_on.blockSignals(True)
                chk_gm_on.setChecked(False)
                chk_gm_on.blockSignals(False)
                # Show toast immediately, then run script in background
                self.toast_requested.emit("Game Mode Disabled ❌", "warning")
                threading.Thread(target=run_powershell_script, args=("gamemode_off.ps1",), daemon=True).start()

        chk_gm_on.toggled.connect(on_gm_on_checked)
        chk_gm_off.toggled.connect(on_gm_off_checked)

        game_mode_row.addWidget(chk_gm_on)
        game_mode_row.addWidget(chk_gm_off)

        # ===== QU LOWEST CHECKBOX =====
        self.qu_lowest_cb = QCheckBox("QU Lowest")
        self.qu_lowest_cb.setStyleSheet(GAME_CB_STYLE)
        game_mode_row.addWidget(self.qu_lowest_cb)
        game_mode_row.addStretch(1)

        lay.addLayout(game_mode_row)
        lay.addStretch(1)

        # lو عندك scripts مختلفة بدّلها
        self.btn_hdd.clicked.connect(self.on_hdd_clicked)
        self.btn_ssd.clicked.connect(self.on_ssd_clicked)
        self.qu_lowest_cb.stateChanged.connect(self.apply_qu_lowest)

    def on_hdd_clicked(self):
        """Open HDD Optimize"""
        dlg = HDDOptimizeDialog(self)
        dlg.show()

    def on_ssd_clicked(self):
        """Open SSD Optimize"""
        dlg = SSDOptimizeDialog(self)
        dlg.show()

    def apply_qu_lowest(self):
        """Apply QU Lowest registry tweak"""
        if self.qu_lowest_cb.isChecked():
            base_dir = BASE_DIR
            reg_path = os.path.join(base_dir, "scripts", "LOWEST QU 24 hex.reg")

            if os.path.exists(reg_path):
                try:
                    result = subprocess.run(["reg", "import", reg_path], shell=True, check=False)
                    if result.returncode == 0:
                        print("[VALHALLA] ✅ QU Lowest registry applied successfully")
                        try:
                            w = self.window()
                            if hasattr(w, 'toast'): w.toast("QU Lowest Applied ✅", "success")
                        except: pass
                    else:
                        print(f"[VALHALLA] ⚠ reg import returned code {result.returncode}")
                        try:
                            w = self.window()
                            if hasattr(w, 'toast'): w.toast("QU Lowest: reg error ⚠", "warning")
                        except: pass
                except Exception as e:
                    print(f"[VALHALLA] ❌ Error applying QU Lowest: {e}")
                    try:
                        w = self.window()
                        if hasattr(w, 'toast'): w.toast(f"QU Lowest Failed ❌", "error")
                    except: pass
            else:
                print(f"[VALHALLA] ⚠ Registry file not found: {reg_path}")
                try:
                    w = self.window()
                    if hasattr(w, 'toast'): w.toast("QU Lowest: file not found ⚠", "warning")
                except: pass


    def run(self, filename: str):
        self.run_requested.emit(os.path.join(self.scripts_dir, filename))


# ======================= PERFORMANCE PAGE =======================
class PerformancePage(QWidget):
    run_requested = Signal(str)

    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        title = QLabel("Performance")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        lay.addWidget(title)

        desc = QLabel(
            "This will boost your PC performance by disabling unnecessary services, background tasks, and features you "
            "don't use. It also reduces ads and notifications, improves responsiveness, and applies a better power plan."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        lay.addSpacing(10)

        # ✅ Icons row (4 فوق + واحدة تحت)
        icons_top = QHBoxLayout()
        icons_top.setSpacing(14)

        icons_bottom = QHBoxLayout()
        icons_bottom.setSpacing(14)

        def icon_btn(img_name: str):
            b = QPushButton()
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedSize(120, 50)
            b.setIcon(QIcon(os.path.join(self.assets_dir, img_name)))
            b.setIconSize(QSize(26, 26))
            b.setStyleSheet("""
                QPushButton{
                    border-radius:12px;
                    background:rgba(0,0,0,0.18);
                    border:1px solid rgba(255,255,255,0.08);
                }
                QPushButton:hover{
                    background:rgba(255,255,255,0.06);
                    border:1px solid rgba(255,255,255,0.14);
                }
            """)
            return b

        self.btn_services = icon_btn("button1.png")
        self.btn_notify = icon_btn("button2.png")
        self.btn_colors = icon_btn("button3.png")
        self.btn_power = icon_btn("button4.png")
        self.btn_tweaks = icon_btn("button5.png")
        self.btn_bimo = icon_btn("bimo.png")

        icons_top.addWidget(self.btn_services)
        icons_top.addWidget(self.btn_notify)
        icons_top.addWidget(self.btn_colors)
        icons_top.addWidget(self.btn_power)

        icons_bottom.addStretch(1)
        icons_bottom.addWidget(self.btn_tweaks)
        icons_bottom.addSpacing(14)
        icons_bottom.addWidget(self.btn_bimo)
        icons_bottom.addStretch(1)

        lay.addLayout(icons_top)
        lay.addSpacing(10)
        lay.addLayout(icons_bottom)

        # ✅ Click handlers
        self.btn_services.clicked.connect(self.on_services_clicked)
        self.btn_notify.clicked.connect(self.open_moon_gui)
        self.btn_colors.clicked.connect(
            lambda: self.run("RestoreColors.ps1")
        )
        self.btn_power.clicked.connect(
            lambda: self.run("maxpowerplane.cmd")
        )
        self.btn_bimo.clicked.connect(self.open_bimo)
        self.btn_tweaks.clicked.connect(self.run_wsval)

        lay.addStretch(1)

        # ✅ Bottom row: Do After Finish + panel beside it
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)

        self.btn_after = action_btn("Do After Finish")
        self.btn_after.setFixedHeight(44)

        self.after_panel = QFrame()
        self.after_panel.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        after_lay = QVBoxLayout(self.after_panel)
        after_lay.setContentsMargins(14, 12, 14, 12)
        after_lay.setSpacing(10)

        t2 = QLabel("Recommended steps after optimization:")
        t2.setStyleSheet("color:rgba(255,255,255,0.90); font-size:12px; font-weight:700;")
        after_lay.addWidget(t2)

        imgs_row = QHBoxLayout()
        imgs_row.setSpacing(10)

        def img_box(img_name: str):
            b = QPushButton()
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedSize(54, 40)

            path = os.path.join(self.assets_dir, img_name)

            b.setStyleSheet("""
                QPushButton{
                    border-radius:10px;
                    border:1px solid rgba(255,255,255,0.10);
                    background:rgba(0,0,0,0.20);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.22);
                    background:rgba(255,255,255,0.05);
                }
            """)

            if os.path.exists(path):
                icon_pix = QIcon(path).pixmap(220, 160)
                b.setIcon(QIcon(icon_pix))
                b.setIconSize(b.size())

            b.clicked.connect(lambda: ImagePopup(path, self).exec())
            return b

        for i in range(1, 10):
            imgs_row.addWidget(img_box(f"{i}.png"))

        after_lay.addLayout(imgs_row)

        bottom_row.addWidget(self.btn_after, 1)
        bottom_row.addWidget(self.after_panel, 2)

        lay.addLayout(bottom_row)

        # ✅ Start closed
        self.after_open = False
        self.after_panel.setMaximumWidth(0)

        self.after_anim = QPropertyAnimation(self.after_panel, b"maximumWidth")
        self.after_anim.setDuration(320)
        self.after_anim.setEasingCurve(QEasingCurve.InOutCubic)

        self.btn_after.clicked.connect(self.toggle_after_panel)


    def toggle_after_panel(self):
        self.after_anim.stop()
        if not self.after_open:
            self.after_anim.setStartValue(0)
            self.after_anim.setEndValue(520)
            self.after_open = True
        else:
            self.after_anim.setStartValue(self.after_panel.maximumWidth())
            self.after_anim.setEndValue(0)
            self.after_open = False
        self.after_anim.start()

    def on_services_clicked(self):
        """Open Gaming Optimizer with GUI terminal"""
        script_path = "RunGamingOptimizer.cmd"
        dlg = PowerShellGuiTerminal(script_path, self)
        dlg.exec()



    def open_moon(self):
        script_path = "moon.ps1"

        cmd = [
            "cmd.exe",
            "/c",
            "start",
            "",
            "powershell.exe",
            "-NoExit",
            "-ExecutionPolicy", "Bypass",
            "-File",
            script_path
        ]
        
        process = subprocess.Popen(
            cmd,
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            text=True
        )
        
        out, _ = process.communicate()
        
        if process.returncode == 0:
            print(f"✅ [VALHALLA] OK → Moon script finished")
        elif "error" in out.lower() or "failed" in out.lower():
            print(f"❌ [VALHALLA] FAIL → Moon script error detected")
        else:
            print(f"⚠ [VALHALLA] UNKNOWN → Moon script Exit Code {process.returncode}")

    def open_bimo(self):
        script_path = os.path.join(
            self.scripts_dir,
            "mainGamingServicesOptimizer.ps1.ps1"
        )
        dlg = PowerShellGuiTerminal(script_path, self)
        dlg.exec()

    def open_moon_gui(self):
        script_path = "moon.ps1"
        dlg = PowerShellGuiTerminal(script_path, self)
        dlg.exec()

    def open_performance(self):
        dlg = PerformanceDialog(self)
        dlg.exec()

    def run(self, filename: str):
        self.run_requested.emit(os.path.join(self.scripts_dir, filename))

    def run_wsval(self):
        self.window().open_terminal_tool("wsval_tweaks.ps1", "Network Optimizer")


# ======================= CHECKUP PAGE =======================
class CheckupPage(QWidget):
    run_requested = Signal(str)
    run_with_args = Signal(str, list)

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        # Root layout - holds the scroll area
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        root.addWidget(scroll)

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        scroll.setWidget(inner)

        lay = QVBoxLayout(inner)
        lay.setContentsMargins(28, 20, 28, 24)
        lay.setSpacing(16)

        title = QLabel("System Checkup & Repair")
        title.setStyleSheet("font-size:26px; font-weight:800; color:white;")
        lay.addWidget(title)

        desc = QLabel(
            "Quickly scan and repair your Windows image, system files, disk health, "
            "and reset networking or update services without dealing with complex commands."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.55); font-size:12px;")
        lay.addWidget(desc)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background:#3a0000; max-height:1px; border:none;")
        lay.addWidget(sep)

        # Grid layout for buttons
        grid = QGridLayout()
        grid.setSpacing(16)
        
        # Checkup Actions Definitions
        # Tuple: (Label, Description, Script_Arg)
        actions = [
            ("DISM CheckHealth", "Quickly check for Windows image corruption", "1"),
            ("DISM ScanHealth", "Deep scan for Windows image corruption", "2"),
            ("DISM RestoreHealth", "Repair Windows image (Internet Required)", "3"),
            ("SFC ScanNow", "Scan and repair corrupted Windows system files", "4"),
            ("Full System Repair", "Runs DISM RestoreHealth followed by SFC ScanNow", "5"),
            ("CHKDSK Check", "Scan C: drive for file system errors", "6"),
            ("CHKDSK Fix", "Fix errors on C: drive (Requires Restart)", "7"),
            ("Windows Update Reset", "Clear update cache & restart services", "9"),
            ("Network Reset", "Flush DNS, reset TCP/IP and Winsock", "10"),
            ("Component Cleanup", "Clean up WinSxS component store", "11"),
            ("SMART HDD Status", "Check quick disk hardware health", "12"),
        ]

        row, col = 0, 0
        for label_text, desc_text, arg in actions:
            card = QFrame()
            card.setFixedHeight(112)
            card.setStyleSheet("""
                QFrame {
                    background: #111111;
                    border: 1px solid rgba(255,255,255,0.10);
                    border-radius: 10px;
                }
                QFrame:hover {
                    background: #1a0a00;
                    border: 1px solid #ff7a18;
                }
            """)
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(16, 12, 16, 12)
            c_lay.setSpacing(4)

            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-size:14px; font-weight:bold; color:#ff7a18; border:none; background:transparent;")
            c_lay.addWidget(lbl)

            d_lbl = QLabel(desc_text)
            d_lbl.setWordWrap(True)
            d_lbl.setStyleSheet("font-size:11px; color:rgba(255,255,255,0.6); border:none; background:transparent;")
            c_lay.addWidget(d_lbl)

            btn = QPushButton("▶  RUN")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(26)
            btn.setStyleSheet("""
                QPushButton {
                    background: #3a0000;
                    color: #ff7a18;
                    font-weight: bold;
                    font-size: 11px;
                    letter-spacing: 1px;
                    border-radius: 4px;
                    border: 1px solid #5c0000;
                }
                QPushButton:hover {
                    background: #ff7a18;
                    color: black;
                    border: 1px solid #ff7a18;
                }
            """)
            # Capture variable arg safely
            btn.clicked.connect(lambda checked=False, a=arg: self.on_action(a))
            c_lay.addWidget(btn)

            grid.addWidget(card, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        lay.addLayout(grid)
        lay.addStretch(1)

    def on_action(self, arg):
        self.run_with_args.emit("checkup_full.bat", [arg])


# ======================= WINDOWS OPTIMIZE PAGE =======================
class WindowsOptimizePage(QWidget):
    run_requested = Signal(str)
    run_with_args = Signal(str, list)

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ================= Scroll Area for Small Screens =================
        container = QScrollArea()
        container.setWidgetResizable(True)
        container.setFrameShape(QFrame.NoFrame)
        container.setStyleSheet("""
            QScrollArea{
                background:transparent;
                border:none;
            }
            QScrollBar:vertical{
                width: 0px;
                background: transparent;
            }
            QScrollBar::handle:vertical{
                background: transparent;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical{
                height: 0px;
            }
        """)

        page_content = QWidget()
        lay = QVBoxLayout(page_content)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(10)

        title = QLabel("Windows Optimize")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        lay.addWidget(title)

        desc = QLabel(
            "This will remove unnecessary background features, reduce system load, "
            "and make Windows faster and lighter for daily use and gaming."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        lay.addSpacing(18)

        # ================= Windows 10/11 Buttons =================
        self.btn_win10 = action_btn("Optimize Windows 10")
        self.btn_win11 = action_btn("Optimize Windows 11 (Soon)")
        self.btn_win10.setFixedHeight(44)
        self.btn_win11.setFixedHeight(44)

        lay.addWidget(self.btn_win10)
        lay.addWidget(self.btn_win11)

        # ================= Divider =================
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background:rgba(255,255,255,0.08);")
        lay.addSpacing(18)
        lay.addWidget(divider)
        lay.addSpacing(18)

        # ================= Win Action Button Style =================
        def win_action_btn(text: str):
            b = QPushButton(text)
            b.setCursor(Qt.PointingHandCursor)

            # ✅ ثبات المقاسات
            b.setMinimumHeight(52)
            b.setMaximumHeight(52)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

            b.setStyleSheet("""
                QPushButton{
                    border-radius:16px;
                    background:rgba(0,0,0,0.28);
                    border:1px solid rgba(255,255,255,0.10);
                    color:white;
                    font-size:13px;
                    font-weight:900;
                    padding: 0 12px;
                }
                QPushButton:hover{
                    background:rgba(255,255,255,0.06);
                    border:1px solid rgba(255,80,0,0.65);
                }
                QPushButton:pressed{
                    background:rgba(0,0,0,0.45);
                }
            """)
            return b

        # ================= Helper: sub-option button =================
        def sub_btn(text: str, color="#ff7a18"):
            b = QPushButton(text)
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumHeight(44)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            b.setStyleSheet(f"""
                QPushButton{{
                    border-radius:10px;
                    background:rgba(0,0,0,0.35);
                    border:1px solid rgba(255,255,255,0.10);
                    color:white; font-size:11px; font-weight:700;
                    padding: 0 8px;
                }}
                QPushButton:hover{{
                    background:rgba(255,120,0,0.15);
                    border:1px solid {color};
                    color:{color};
                }}
                QPushButton:pressed{{ background:rgba(0,0,0,0.5); }}
            """)
            return b

        def section_label(text):
            lbl = QLabel(text)
            lbl.setStyleSheet("color:rgba(255,160,60,0.85); font-size:10px; font-weight:800; "
                              "letter-spacing:1px; padding: 6px 0 2px 0; background:transparent;")
            return lbl

        # ── SV Valhalla ──────────────────────────────────────────────
        lay.addWidget(section_label("  SV VALHALLA  —  Services Controller"))
        sv_row = QHBoxLayout()
        sv_row.setSpacing(8)
        btn_sv_1 = sub_btn("Recommended (Safe)")
        btn_sv_2 = sub_btn("SSD Only")
        btn_sv_3 = sub_btn("Disable BFE", "#ff3b3b")
        btn_sv_1.clicked.connect(lambda: self.run_with_args.emit("sv valhalla.ps1", ["-Mode", "1"]))
        btn_sv_2.clicked.connect(lambda: self.run_with_args.emit("sv valhalla.ps1", ["-Mode", "2"]))
        btn_sv_3.clicked.connect(lambda: self.run_with_args.emit("sv valhalla.ps1", ["-Mode", "3"]))
        sv_row.addWidget(btn_sv_1)
        sv_row.addWidget(btn_sv_2)
        sv_row.addWidget(btn_sv_3)
        lay.addLayout(sv_row)

        # ── VAL Master ───────────────────────────────────────────────
        lay.addWidget(section_label("  VAL MASTER  —  System Profile Optimizer"))
        master_row = QHBoxLayout()
        master_row.setSpacing(8)
        btn_m_1 = sub_btn("Gamer Mode")
        btn_m_2 = sub_btn("Streamer Mode")
        btn_m_3 = sub_btn("Restore Default")
        btn_m_1.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Master_Optimizer.ps1", ["-Mode", "1"]))
        btn_m_2.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Master_Optimizer.ps1", ["-Mode", "2"]))
        btn_m_3.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Master_Optimizer.ps1", ["-Mode", "3"]))
        master_row.addWidget(btn_m_1)
        master_row.addWidget(btn_m_2)
        master_row.addWidget(btn_m_3)
        lay.addLayout(master_row)

        # ── Fix Background ───────────────────────────────────────────
        lay.addWidget(section_label("  FIX BACKGROUND  —  Background Apps Control"))
        bg_row = QHBoxLayout()
        bg_row.setSpacing(8)
        btn_bg_1 = sub_btn("Disable BG Apps (Gaming)")
        btn_bg_2 = sub_btn("Enable BG Apps (Streamer)")
        btn_bg_3 = sub_btn("Repair Windows (DISM+SFC)")
        btn_bg_1.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Background_Repair.ps1", ["-Mode", "1"]))
        btn_bg_2.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Background_Repair.ps1", ["-Mode", "2"]))
        btn_bg_3.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Background_Repair.ps1", ["-Mode", "3"]))
        bg_row.addWidget(btn_bg_1)
        bg_row.addWidget(btn_bg_2)
        bg_row.addWidget(btn_bg_3)
        lay.addLayout(bg_row)

        # ── Extra Gaming Tweaks ───────────────────────────────────────────
        lay.addWidget(section_label("  QUICK ACTIONS"))
        quick_grid = QGridLayout()
        quick_grid.setHorizontalSpacing(10)
        quick_grid.setVerticalSpacing(10)
        quick_grid.setColumnStretch(0, 1)
        quick_grid.setColumnStretch(1, 1)

        btn_power_off   = win_action_btn("Turn OFF Power Throttling")
        btn_power_restore = win_action_btn("Restore Default Power Throttling")
        btn_master_res = win_action_btn("MASTER RESTORE (DEFAULTS)")
        btn_master_res.setStyleSheet("background: rgba(255,100,0,0.3); border: 2px solid #ff7a18; color: white; font-weight: 900;")

        btn_power_off.clicked.connect(lambda: self.window().open_terminal_tool("Turn OFF Power Throttling.ps1", "Power Throttling"))
        btn_power_restore.clicked.connect(lambda: self.window().open_terminal_tool("Restore Default power throtlling.ps1", "Power Restore"))
        btn_master_res.clicked.connect(lambda: self.window().open_terminal_tool("res.ps1", "MASTER SYSTEM RESTORE"))

        quick_grid.addWidget(btn_power_off, 0, 0)
        quick_grid.addWidget(btn_power_restore, 0, 1)
        quick_grid.addWidget(btn_master_res, 1, 0, 1, 2)
        lay.addLayout(quick_grid)

        lay.addWidget(section_label("  EXTRA GAMING TWEAKS"))
        extra_row = QHBoxLayout()
        extra_row.setSpacing(8)
        btn_extra_apply   = sub_btn("Apply Extra Tweaks")
        btn_extra_restore = sub_btn("Restore Defaults")
        btn_extra_apply.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Extra_Gaming_Tweaks.ps1", ["-Mode", "1"]))
        btn_extra_restore.clicked.connect(lambda: self.run_with_args.emit("VALHALLA_Extra_Gaming_Tweaks.ps1", ["-Mode", "2"]))
        extra_row.addWidget(btn_extra_apply)
        extra_row.addWidget(btn_extra_restore)
        lay.addLayout(extra_row)

        lay.addStretch(1)


        # ================= Add to Scroll Area =================
        container.setWidget(page_content)
        root.addWidget(container)

        # ================= Events =================
        self.btn_win10.clicked.connect(lambda: self.window().open_terminal_tool("win 10.ps1", "Windows 10 Optimizer"))
        self.btn_win11.clicked.connect(lambda: VAL_MSG(self, "VALHALLA", "Windows 11 tweaks are coming soon ✅", "info"))

    def run(self, filename: str):
        self.run_requested.emit(os.path.join(self.scripts_dir, filename))


# ======================= SIZE CALCULATOR WORKER (THREADED) =======================
class SizeCalculatorWorker(QThread):
    """Worker thread for calculating folder sizes without blocking UI"""
    progress = Signal(int)  # Emits calculated size in MB
    finished = Signal()

    def __init__(self, paths: list):
        super().__init__()
        self.paths = paths
        self.total_bytes = 0
        self.MAX_FILES = 20000  # Limit to prevent excessive scanning
        self.file_count = 0

    def run(self):
        """Calculate total size of all paths in background thread"""
        for path in self.paths:
            if self.file_count >= self.MAX_FILES:
                break
            self.total_bytes += self._folder_size_bytes(path)
        
        est_mb = int(self.total_bytes / (1024 * 1024))
        self.progress.emit(est_mb)
        self.finished.emit()

    def _folder_size_bytes(self, path: str) -> int:
        """Safely calculate folder size with file limit"""
        total = 0
        try:
            if not path or not os.path.exists(path):
                return 0
            for root, _, files in os.walk(path):
                for f in files:
                    if self.file_count >= self.MAX_FILES:
                        return total
                    fp = os.path.join(root, f)
                    try:
                        total += os.path.getsize(fp)
                        self.file_count += 1
                    except:
                        pass
        except:
            return 0
        return total


# ======================= VALHALLA TERMINAL WIDGET =======================
class ValhallaTerminalWidget(QWidget):
    """Terminal widget with console, input, and close button"""
    close_clicked = Signal()
    input_entered = Signal(str)

    def __init__(self, title="VALHALLA TERMINAL"):
        super().__init__()

        self.setStyleSheet("""
        QWidget{ background:#0b0b0b; border-radius:12px; }
        QPlainTextEdit{
            background:#050505; color:#00ff9c; font-family:Consolas;
            font-size:14px; border:1px solid rgba(255,255,255,0.08);
            padding:10px; border-radius:8px;
        }
        QLineEdit{
            background:#070707; color:#eaeaea; font-family:Consolas;
            border:1px solid rgba(255,255,255,0.08);
            padding:8px 10px; border-radius:8px;
        }
        QPushButton{
            background:#141414; color:#eaeaea; border:1px solid rgba(255,255,255,0.08);
            border-radius:8px; padding:6px 10px;
        }
        QPushButton:hover{ background:#1b1b1b; }
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        # Header
        header = QHBoxLayout()
        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet("color:white; font-weight:800; font-size:16px;")
        header.addWidget(self.title_lbl)
        header.addStretch(1)
        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedWidth(36)
        self.btn_close.clicked.connect(self.close_clicked.emit)
        header.addWidget(self.btn_close)
        lay.addLayout(header)

        # Console
        self.console = QPlainTextEdit()
        self.console.setReadOnly(False)
        lay.addWidget(self.console, 1)

        # Input line
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type command and press Enter...")
        self.input.returnPressed.connect(self._on_enter)
        lay.addWidget(self.input)

    def _on_enter(self):
        txt = self.input.text().strip()
        if txt:
            self.input_entered.emit(txt)
            self.input.clear()

    def append(self, text: str):
        self.console.appendPlainText(text)
        self.console.ensureCursorVisible()

    def write_raw(self, text: str):
        self.console.insertPlainText(text)
        self.console.ensureCursorVisible()


# ======================= VALHALLA SCRIPT QUEUE =======================
class ValhallaScriptQueue(QObject):
    """Queue-based script runner with sequential execution and output capture"""
    all_done = Signal()
    started_script = Signal(str)
    finished_script = Signal(str, int)

    def __init__(self, terminal):
        super().__init__()
        self.term = terminal
        self.queue = []
        self.current = None
        self.proc = None

    def start_queue(self, scripts: list):
        pass

    def start_queue(self, scripts: list):
        self.queue = [s for s in scripts if os.path.exists(s)]
        if not self.queue:
            self.term.append("[ERROR] No valid scripts to run.\n")
            self.all_done.emit()
            return
        self.term.append("[VALHALLA] Starting queue...\n")
        self._run_next()

    def _run_next(self):
        if not self.queue:
            self.current = None
            self.term.append("\n[VALHALLA] ALL SCRIPTS FINISHED ✅\n")
            self.all_done.emit()
            return

        self.current = self.queue.pop(0)
        name = os.path.basename(self.current)
        self.term.append(f"\n[▶ RUNNING] {name}")
        self.term.append("="*60 + "\n")

        # ===== OPEN SCRIPT IN TOOL TERMINAL POPUP =====
        terminal = ToolTerminal(self.current, title=f"VALHALLA - {name}", parent=None)
        terminal.exec()
        
        # ===== SIMULATE FINISHED SIGNAL AFTER TERMINAL CLOSES =====
        self.finished_script.emit(self.current or "", 0)
        QTimer.singleShot(100, self._run_next)

    def _on_finished(self, code, status):
        name = os.path.basename(self.current) if self.current else "unknown"
        self.term.append(f"\n[✔ FINISHED] {name} (code={code})\n")
        self.finished_script.emit(self.current or "", int(code))
        QTimer.singleShot(50, self._run_next)

    def _read_output(self):
        data = bytes(self.proc.readAll()).decode(errors="ignore")
        self.term.write_raw(data)

    def send_input(self, txt: str):
        if self.proc.state() == QProcess.Running:
            self.proc.write((txt + "\n").encode())

    def stop_current_and_next(self):
        if self.proc.state() != QProcess.NotRunning:
            self.term.append("\n[⚠ STOP] Current script terminated by user\n")
            self.proc.kill()
            self.proc.waitForFinished(2000)
        QTimer.singleShot(50, self._run_next)


# ======================= CLEANER SCRIPT MAPPING =======================
# Each checkbox key → its own dedicated script file.
CLEANER_SCRIPT_MAP = {
    "temp":     "valcleaner.bat",
    "shader":   "dscleaner.bat",
    "delivery": "docleaner.bat",
    "update":   "wucleaner.bat",
    "ram":      "sscleaner.bat",
    "nfa":      "nfcleaner.bat",
}

class DiskScanWorker(QObject):
    finished = Signal(dict)
    def __init__(self, scan_paths):
        super().__init__()
        self.scan_paths = scan_paths
    def run(self):
        results = {}
        for key, paths in self.scan_paths.items():
            if not paths: continue
            size = 0
            for p in paths:
                if os.path.exists(p):
                    for r, _, files in os.walk(p):
                        for f in files:
                            try: size += os.path.getsize(os.path.join(r, f))
                            except: pass
            results[key] = size
        self.finished.emit(results)

# ======================= CLEANER PAGE =======================
class CleanerPage(QWidget):
    # Real sizes will be populated by the background scanner
    # These are fallback values only (shown before scan completes)
    FALLBACK_SIZES = {
        "temp":     200 * 1024 * 1024,
        "shader":   100 * 1024 * 1024,
        "delivery": 150 * 1024 * 1024,
        "update":   200 * 1024 * 1024,
        "ram":       50 * 1024 * 1024,
        "nfa":      700 * 1024 * 1024,
    }

    # Folders to scan per key
    SCAN_PATHS = {
        "temp":     [os.environ.get("TEMP", ""), "C:\\Windows\\Temp", "C:\\Windows\\Prefetch"],
        "shader":   [
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "D3DSCache"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "AMD", "DxCache"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "NVIDIA", "DXCache"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "NVIDIA", "GLCache"),
        ],
        "delivery": ["C:\\Windows\\SoftwareDistribution\\DeliveryOptimization"],
        "update":   ["C:\\Windows\\SoftwareDistribution\\Download"],
        "ram":      [],
        "nfa":      [],
    }

    SCRIPT_MAP = {
        "temp":     "valcleaner.bat",
        "shader":   "dscleaner.bat",
        "delivery": "docleaner.bat",
        "update":   "wucleaner.bat",
        "ram":      "sscleaner.bat",
        "nfa":      "nfcleaner.bat",
    }

    # Estimated sizes for each task (in bytes)
    ESTIMATED_SIZES = {
        "temp": 500 * 1024 * 1024,      # 500 MB
        "shader": 200 * 1024 * 1024,    # 200 MB
        "delivery": 300 * 1024 * 1024,  # 300 MB
        "update": 400 * 1024 * 1024,    # 400 MB
        "ram": 300 * 1024 * 1024,       # 300 MB (fake estimate)
        "nfa": 2000 * 1024 * 1024,      # 2000 MB (all-in-one)
    }

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        self.total_checked = 0
        self.max_items = 6
        self._wave_phase = 0.0
        self._fill_percent = 0
        # Real sizes from disk scan (starts with fallback values)
        self._real_sizes = dict(self.FALLBACK_SIZES)
        self._scan_done = False

        main = QHBoxLayout(self)
        main.setContentsMargins(28, 20, 28, 20)
        main.setSpacing(22)

        # LEFT
        left = QVBoxLayout()
        left.setSpacing(14)

        title = QLabel("Cleaner")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        left.addWidget(title)

        desc = QLabel(
            "This will clear cache and temporary files, clean system junk, and remove unused data "
            "stored on your drive and memory to improve performance."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        left.addWidget(desc)

        left.addSpacing(14)

        self.start_circle = QFrame()
        self.start_circle.setFixedSize(190, 190)
        self.start_circle.setStyleSheet("""
            QFrame{
                border-radius:95px;
                background:rgba(0,0,0,0.35);
                border:4px solid rgba(255,255,255,0.10);
            }
        """)

        self.water_container = QFrame(self.start_circle)
        self.water_container.setGeometry(0, 0, 190, 190)
        self.water_container.setStyleSheet("background:transparent;")
        self.water_container.setMask(QRegion(0, 0, 190, 190, QRegion.Ellipse))

        # Wave layers for realistic water effect
        self.water = QFrame(self.water_container)
        self.water.setGeometry(0, 190, 210, 30)  # wider than circle for wave overflow
        self.water.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(255,122,24,0.85),
                stop:1 rgba(180,60,0,0.70));
        """)

        self.water2 = QFrame(self.water_container)
        self.water2.setGeometry(-10, 190, 210, 30)
        self.water2.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(255,160,60,0.45),
                stop:1 rgba(255,100,0,0.20));
        """)

        self.start_btn = QPushButton("START", self.start_circle)
        self.start_btn.raise_()
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.setFixedSize(190, 190)
        self.start_btn.setStyleSheet("""
            QPushButton{
                border:none;
                background:transparent;
                color:white;
                font-size:22px;
                font-weight:900;
                letter-spacing:1px;
            }
            QPushButton:hover{ color:rgba(255,255,255,0.95); }
            QPushButton:disabled{ color:rgba(255,255,255,0.35); }
        """)

        left.addWidget(self.start_circle, 0, Qt.AlignLeft)
        left.addStretch(1)

        main.addLayout(left, 1)

        # RIGHT
        right_box = QFrame()
        right_box.setFixedWidth(340)
        right_box.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        r = QVBoxLayout(right_box)
        r.setContentsMargins(16, 14, 16, 14)
        r.setSpacing(10)

        header = QLabel("⚙  SELECT ITEMS")
        header.setStyleSheet("color:rgba(255,255,255,0.92); font-size:16px; font-weight:900;")
        r.addWidget(header)

        def make_check(text: str, checked=True):
            cb = QCheckBox(text)
            cb.setChecked(checked)
            cb.setStyleSheet("""
                QCheckBox{
                    color:rgba(255,255,255,0.78);
                    font-size:12px;
                    font-weight:600;
                    padding:6px 4px;
                }
                QCheckBox::indicator{
                    width:16px;
                    height:16px;
                }
            """)
            return cb

        self.cb_temp = make_check("Temporary Files  (Temp)")
        self.cb_shader = make_check("DirectX Shader Cache  (D3DSCache)")
        self.cb_delivery = make_check("Delivery Optimization  (DO Cache)")
        self.cb_update = make_check("Update Leftovers  (Windows Update)")
        self.cb_ram = make_check("RAM Cache Clean  (RAM)")
        self.cb_nfa = make_check("NFA Cleaner (All-in-One)  (ALL)", checked=False)
        self.cb_nfa.stateChanged.connect(self.handle_nfa_toggle)

        for cb in [self.cb_temp, self.cb_shader, self.cb_delivery, self.cb_update, self.cb_ram, self.cb_nfa]:
            cb.stateChanged.connect(self.recalc_fill)
            r.addWidget(cb)

        r.addSpacing(8)

        row = QHBoxLayout()
        est = QLabel("Estimated Size:")
        est.setStyleSheet("color:rgba(255,255,255,0.60); font-size:11px;")
        row.addWidget(est)

        self.est_value = QLabel("~ 0 MB")
        self.est_value.setStyleSheet("color:rgba(255,255,255,0.90); font-size:11px; font-weight:700;")

        row.addStretch(1)
        row.addWidget(self.est_value)
        r.addLayout(row)

        r.addStretch(1)

        main.addWidget(right_box)

        # Wave animation timer
        self.wave_timer = QTimer(self)
        self.wave_timer.timeout.connect(self._tick_wave)
        self.wave_timer.start(30)  # ~33fps

        # Static fill animation (for immediate fill jumps)
        self.anim = QPropertyAnimation(self.water, b"geometry")
        self.anim.setDuration(400)
        self.anim.setEasingCurve(QEasingCurve.InOutCubic)

        self.start_btn.clicked.connect(self.on_start)
        self.recalc_fill()

        # Start background disk scan immediately
        self._start_disk_scan()

    def _start_disk_scan(self):
        """Launch background thread to measure real folder sizes"""
        self.est_value.setText("Scanning...")
        self._scan_thread = QThread()
        self._scan_worker = DiskScanWorker(self.SCAN_PATHS)
        self._scan_worker.moveToThread(self._scan_thread)
        self._scan_thread.started.connect(self._scan_worker.run)
        self._scan_worker.finished.connect(self._on_scan_done)
        self._scan_worker.finished.connect(self._scan_thread.quit)
        self._scan_thread.start()

    def _on_scan_done(self, sizes: dict):
        """Called when disk scan completes - update real sizes and refresh UI"""
        self._real_sizes = sizes
        self._scan_done = True
        self.recalc_fill()

    def get_selected_items(self) -> dict:
        """Get currently selected items as a dictionary"""
        return {
            "temp": self.cb_temp.isChecked(),
            "shader": self.cb_shader.isChecked(),
            "delivery": self.cb_delivery.isChecked(),
            "update": self.cb_update.isChecked(),
            "ram": self.cb_ram.isChecked(),
            "nfa": self.cb_nfa.isChecked(),
        }

    def calc_estimated_bytes(self) -> int:
        """Calculate REAL bytes from disk scan (or fallback if scan not done)"""
        selected = self.get_selected_items()

        if selected["nfa"]:
            # All-in-one = sum of all individual sizes
            return sum(self._real_sizes.get(k, 0) for k in ["temp", "shader", "delivery", "update"])

        total = 0
        for key in ["temp", "shader", "delivery", "update", "ram"]:
            if selected[key]:
                total += self._real_sizes.get(key, self.FALLBACK_SIZES.get(key, 0))
        return total

    def bytes_to_mb(self, b: int) -> int:
        """Convert bytes to MB"""
        return int(b / (1024 * 1024))

    def handle_nfa_toggle(self):
        """Toggle NFA override - disables AND unchecks all others when ON, restores when OFF"""
        nfa_on = self.cb_nfa.isChecked()
        for cb in [self.cb_temp, self.cb_shader, self.cb_delivery, self.cb_update, self.cb_ram]:
            cb.setEnabled(not nfa_on)
            if nfa_on:
                cb.blockSignals(True)
                cb.setChecked(False)
                cb.blockSignals(False)
        self.recalc_fill()

    def recalc_fill(self):
        """Recalculate fill percentage and update UI"""
        selected = self.get_selected_items()
        self.total_checked = sum(selected.values())

        est_mb = self.bytes_to_mb(self.calc_estimated_bytes())
        
        # Dynamic max: use 1500 as baseline, but adapt to actual estimate
        max_mb = max(1500, int(est_mb * 1.2))
        percent = int(min(100, (est_mb / max_mb) * 100)) if max_mb else 0

        self.est_value.setText(f"~ {est_mb} MB")
        self.set_fill(percent)

        self.start_btn.setEnabled(self.total_checked > 0)

    def _tick_wave(self):
        """Called every 30ms to animate the wave oscillation"""
        import math
        self._wave_phase += 0.08
        size = 190
        h = int(size * (self._fill_percent / 100))
        y_base = size - h

        # Wave 1: main wave
        wave1_offset = int(math.sin(self._wave_phase) * 5)
        self.water.setGeometry(-5, y_base + wave1_offset, 210, h + 10)

        # Wave 2: trailing wave (phase shifted)
        wave2_offset = int(math.sin(self._wave_phase + 1.2) * 4)
        self.water2.setGeometry(-10, y_base + wave2_offset + 3, 210, h + 10)

    def set_fill(self, percent: int):
        """Set target fill percentage - wave will animate smoothly"""
        self._fill_percent = max(0, min(100, percent))

    def drain_animation(self):
        """Animate water draining when cleaning starts"""
        import math
        steps = 20
        start = self._fill_percent

        def _drain_step(i=0):
            if i > steps:
                return
            self._fill_percent = max(0, start - int((start * i) / steps))
            QTimer.singleShot(30, lambda: _drain_step(i + 1))

        _drain_step()

    def set_busy(self, busy: bool):
        """Disable/enable controls while running"""
        for cb in [self.cb_temp, self.cb_shader, self.cb_delivery, self.cb_update, self.cb_ram, self.cb_nfa]:
            cb.setEnabled(not busy)
        self.start_btn.setEnabled((not busy) and self.total_checked > 0)

    def on_start(self):
        """Start cleaning - each checked item opens its own dedicated script terminal"""
        # NFA = All-in-One: run ONLY nfcleaner.bat, ignore all other checkboxes
        if self.cb_nfa.isChecked():
            script_path = os.path.join(self.scripts_dir, self.SCRIPT_MAP["nfa"])
            self.set_busy(True)
            self.drain_animation()
            if os.path.exists(script_path):
                term = PowerShellGuiTerminal(script_path, parent=self)
                term.show()
            else:
                log(f"[Cleaner] NFA script not found: {script_path}", "WARN")
            QTimer.singleShot(1500, lambda: self.set_busy(False))
            return

        # Individual mode: collect each checked item → its own unique script
        cb_key_map = [
            (self.cb_temp,     "temp"),
            (self.cb_shader,   "shader"),
            (self.cb_delivery, "delivery"),
            (self.cb_update,   "update"),
            (self.cb_ram,      "ram"),
        ]

        scripts_to_run = []
        seen = set()
        for cb, key in cb_key_map:
            if cb.isChecked():
                script_name = self.SCRIPT_MAP.get(key)
                if script_name and script_name not in seen:
                    seen.add(script_name)
                    scripts_to_run.append(script_name)

        if not scripts_to_run:
            return

        self.set_busy(True)
        self.drain_animation()

        # Open each unique script in its own independent terminal window
        for script_name in scripts_to_run:
            script_path = os.path.join(self.scripts_dir, script_name)
            if os.path.exists(script_path):
                term = PowerShellGuiTerminal(script_path, parent=self)
                term.show()
            else:
                log(f"[Cleaner] Script not found: {script_path}", "WARN")

        # Re-enable UI after all terminals have launched
        QTimer.singleShot(1500, lambda: self.set_busy(False))

    def on_done(self):
        """Reset UI when cleaning finishes"""
        self.set_busy(False)
        self.recalc_fill()


# ======================= RAM OPTIMIZE PAGE =======================
class RamOptimizePage(QWidget):
    run_requested = Signal(str)
    run_requested_multi = Signal(list)

    def __init__(self, scripts_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        title = QLabel("RAM Optimize")
        title.setStyleSheet("color:white; font-size:28px; font-weight:900;")
        lay.addWidget(title)

        desc = QLabel(
            "Make your RAM work with full max performance, reduce background load, "
            "and focus your memory power on gaming and responsiveness."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        # ====== Box ======
        box = QFrame()
        box.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        b = QVBoxLayout(box)
        b.setContentsMargins(16, 14, 16, 14)
        b.setSpacing(10)

        header = QLabel("⚙  RAM TWEAKS")
        header.setStyleSheet("color:rgba(255,255,255,0.92); font-size:16px; font-weight:900;")
        b.addWidget(header)

        # ====== Toggle Style ======
        def make_toggle(text):
            cb = QCheckBox(text)
            cb.setCursor(Qt.PointingHandCursor)
            cb.setLayoutDirection(Qt.RightToLeft)

            cb.setStyleSheet("""
                QCheckBox{
                    color:rgba(255,255,255,0.85);
                    font-size:12px;
                    font-weight:650;
                    padding:6px 0px;
                }

                /* خلي مسافة قبل النص عشان indicator يفضل على اليمين */
                QCheckBox::indicator{
                    width:46px;
                    height:24px;
                    border-radius:12px;
                    background:rgba(255,255,255,0.14);
                    margin-left:10px;     /* ✅ مسافة بين النص و التوجلز */
                }

                QCheckBox::indicator:unchecked{
                    background:rgba(255,255,255,0.14);
                    border:1px solid rgba(255,255,255,0.12);
                }

                QCheckBox::indicator:checked{
                    background:rgba(0,255,0,0.40);
                    border:1px solid rgba(0,255,0,0.65);
                }
            """)
            return cb

        # ====== Toggles ======
        self.t_ram8 = make_toggle("RAM 8GB  (Apply Profile)")
        self.t_ram16 = make_toggle("RAM 16GB  (Apply Profile)")
        self.t_ram32 = make_toggle("RAM 32GB  (Apply Profile)")
        self.t_custom = make_toggle("Custom  (Type Your RAM)")

        self.t_win32 = make_toggle("Apply Win32 Priority")
        self.t_taskbar = make_toggle("Taskbar Cleanup")
        self.t_notif = make_toggle("Disable Notification Center")
        self.t_widgets = make_toggle("Disable Widgets")

        self.t_kernel = make_toggle("Apply Kernel Tweaks")
        self.t_threaddpc = make_toggle("Apply ThreadDPC Enable")
        self.t_dpcisr = make_toggle("Apply DPC/ISR Latency Tweak")

        self.t_restore = make_toggle("Restore All")

        # ====== Grid (صفين جنب بعض) ======
        # ✅ Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea{
                border:none;
                background:transparent;
            }
            QScrollBar:vertical{
                background:rgba(0,0,0,0.15);
                width:8px;
                border-radius:4px;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.25);
                border-radius:4px;
                min-height:30px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.40);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical{
                height:0px;
            }
        """)

        # ✅ Container inside scroll
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(10)

        # ✅ هنا اعمل grid العمودين بتوعك
        grid = QHBoxLayout()
        grid.setSpacing(25)

        col1 = QVBoxLayout()
        col1.setSpacing(10)

        col2 = QVBoxLayout()
        col2.setSpacing(10)

        grid.addLayout(col1, 1)
        grid.addLayout(col2, 1)

        # ✅ مثال توزيع التوجلز
        col1.addWidget(self.t_ram8)
        col1.addWidget(self.t_ram16)
        col1.addWidget(self.t_ram32)
        col1.addWidget(self.t_custom)

        col1.addWidget(self.t_win32)
        col1.addWidget(self.t_taskbar)
        col1.addWidget(self.t_notif)

        col2.addWidget(self.t_widgets)
        col2.addWidget(self.t_kernel)
        col2.addWidget(self.t_threaddpc)
        col2.addWidget(self.t_dpcisr)
        col2.addWidget(self.t_restore)
        col2.addStretch(1)

        scroll_layout.addLayout(grid)
        scroll_content.setLayout(scroll_layout)

        scroll.setWidget(scroll_content)

        # ✅ اضيفه تحت الهيدر في الصندوق
        b.addWidget(scroll, 1)

        # ================= MENU BUTTON (LEFT OF SCROLL) =================
        self.menu_btn = QPushButton("⚙", scroll.viewport())
        self.menu_btn.setCursor(Qt.PointingHandCursor)
        self.menu_btn.setFixedSize(44, 44)
        self.menu_btn.move(10, 10)
        self.menu_btn.raise_()
        self.menu_btn.setAttribute(Qt.WA_TransparentForMouseEvents, False)

        self.menu_btn.setStyleSheet("""
            QPushButton{
                border:none;
                border-radius:14px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
                color:white;
                font-size:20px;
                font-weight:900;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.08);
                border:1px solid rgba(255,255,255,0.16);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.45);
            }
        """)

        # ✅ توصيل الزرار بالفنكشن
        self.menu_btn.clicked.connect(self.open_ram_menu)
        print("MENU BTN CONNECTED ✅")

        # ===== Launch Button =====
        self.btn_apply = launch_btn("APPLY")
        b.addSpacing(10)
        b.addWidget(self.btn_apply)

        lay.addWidget(box)
        lay.addStretch(1)

        # ===== Events =====
        self.btn_apply.clicked.connect(self.apply_selected)

        # لو user عمل ON لـ RAM profile واحد → نقفل الباقيين (اختيار واحد بس)
        for t in [self.t_ram8, self.t_ram16, self.t_ram32, self.t_custom]:
            t.stateChanged.connect(self.only_one_ram_profile)

    def only_one_ram_profile(self):
        sender = self.sender()
        if sender.isChecked():
            for t in [self.t_ram8, self.t_ram16, self.t_ram32, self.t_custom]:
                if t != sender:
                    t.blockSignals(True)
                    t.setChecked(False)
                    t.blockSignals(False)

    def apply_selected(self):
        # Build list of scripts to run and track what's being applied
        scripts = []
        applied = []

        # RAM Profiles
        if self.t_ram8.isChecked():
            scripts.append("8GB Ram.reg")
            applied.append("RAM 8GB Profile")
        elif self.t_ram16.isChecked():
            scripts.append("16GB Ram.reg")
            applied.append("RAM 16GB Profile")
        elif self.t_ram32.isChecked():
            scripts.append("32GB Ram.reg")
            applied.append("RAM 32GB Profile")
        elif self.t_custom.isChecked():
            scripts.append("ram_custom.ps1")
            applied.append("Custom RAM Profile")

        # Other tweaks
        if self.t_win32.isChecked():
            scripts.append("Regy.reg")
            applied.append("Win32 Priority Tweaks")

        if self.t_kernel.isChecked():
            scripts.append("Kernel.reg")
            applied.append("Kernel Tweaks")

        if self.t_threaddpc.isChecked():
            scripts.append("ThrdDpcDi.reg")
            applied.append("ThreadDPC Enable")

        if self.t_dpcisr.isChecked():
            scripts.append("DPC-ISR lat.reg")
            applied.append("DPC/ISR Latency Tweak")

        # Linked Tweaks (Now real scripts)
        if self.t_taskbar.isChecked():
            scripts.append("taskbar_cleanup.ps1")
            applied.append("Taskbar Cleanup")

        if self.t_notif.isChecked():
            scripts.append("disable_notification.ps1")
            applied.append("Notification Center Disabled")

        if self.t_widgets.isChecked():
            scripts.append("disable_widgets.ps1")
            applied.append("Widgets Disabled")

        if self.t_restore.isChecked():
            scripts.append("restore_all.ps1")
            applied.append("Restore All Defaults")

        # Check if anything is selected
        if not scripts:
            VAL_MSG(self, "VALHALLA", "⚠️ Please enable at least one tweak first.", "warning")
            return

        # Show what will be applied
        msg = ""
        
        if applied:
            msg += "✅ Applied Tweaks:\n\n" + "\n".join([f"• {x}" for x in applied])
        
        if applied:
            msg += "\n\n🔁 Restart your PC for best performance."
        
        VAL_MSG(self, "VALHALLA", msg)

        # Emit the list of scripts only if there are any to run
        if scripts:
            self.run_requested_multi.emit(scripts)

    def open_ram_menu(self):
        script_path = os.path.join(self.scripts_dir, "menu.ps1")

        if not os.path.exists(script_path):
            VAL_MSG(self, "VALHALLA", f"Menu Not Found ❌\n{script_path}", "warning")
            return

        # Launch the interactive menu in the stylized GUI terminal
        self.term = PowerShellGuiTerminal(script_path, parent=self)
        self.term.show()


# ======================= IMAGE POPUP =======================
class ImagePopup(QDialog):
    def __init__(self, img_path: str, parent=None, title=None):
        super().__init__(parent)
        if title:
            self.setWindowTitle(title)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(900, 520)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)

        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                background: rgba(10,10,10,0.92);
                border-radius: 18px;
                border: 1px solid rgba(255,80,0,0.6);
            }
        """)
        lay.addWidget(frame)

        f = QVBoxLayout(frame)

        lbl = QLabel()
        lbl.setAlignment(Qt.AlignCenter)

        pix = QPixmap(img_path)
        lbl.setPixmap(
            pix.scaled(
                860, 480,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )

        f.addWidget(lbl)

        # click anywhere to close
        frame.mousePressEvent = lambda e: self.close()


# ======================= IMAGE VIEWER =======================
class ImageViewer(QMainWindow):
    def __init__(self, pixmap):
        super().__init__()
        self.setWindowTitle("VALHALLA Viewer")
        self.resize(1100, 700)
        self.setMinimumSize(900, 520)

        w = QLabel()
        w.setAlignment(Qt.AlignCenter)
        w.setStyleSheet("background:black;")

        w.setPixmap(pixmap.scaled(880, 500, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.setCentralWidget(w)


# ======================= VALHALLA MESSAGE BOX =======================

# Global queue — one message shows at a time
_VAL_MSG_QUEUE  = []
_VAL_MSG_ACTIVE = None


class ValhallaMessage(QWidget):
    """Animated, auto-dismissing message popup with queue support."""

    def __init__(self, title, message, parent=None, kind="info", duration=3000, on_closed=None):
        super().__init__(parent)
        self._on_closed = on_closed
        self._duration  = duration
        self._drag_pos  = None

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setFixedSize(420, 185)

        colors = {
            "info":    "#ff7a18",
            "error":   "#ff3b3b",
            "ok":      "#2ecc71",
            "warning": "#ffb300",
            "success": "#2ecc71",
        }
        accent = colors.get(kind, "#ff7a18")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        frame = QWidget(self)
        frame.setObjectName("val_frame")
        frame.setStyleSheet(f"""
            QWidget#val_frame {{
                background: rgba(10,10,10,0.97);
                border-radius: 14px;
                border: 1.5px solid {accent};
            }}
        """)
        outer.addWidget(frame)

        main = QVBoxLayout(frame)
        main.setContentsMargins(22, 16, 22, 14)
        main.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet(
            f"color:{accent}; font-size:14px; font-weight:900; "
            "letter-spacing:2px; text-transform:uppercase; background:transparent;")
        main.addWidget(lbl_title)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background:{accent}; max-height:1px; border:none; margin:0 16px;")
        main.addWidget(sep)

        lbl_msg = QLabel(message)
        lbl_msg.setAlignment(Qt.AlignCenter)
        lbl_msg.setWordWrap(True)
        lbl_msg.setStyleSheet(
            "color:rgba(255,255,255,0.90); font-size:13px; font-weight:600; "
            "padding:6px; background:transparent;")
        main.addWidget(lbl_msg)

        btn = QPushButton("OK")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(32)
        btn.clicked.connect(self._animate_out)
        btn.setStyleSheet(f"""
            QPushButton {{
                border-radius:8px; background:{accent};
                color:black; font-size:12px; font-weight:900; letter-spacing:1px;
            }}
            QPushButton:hover {{ background:white; }}
        """)
        main.addWidget(btn)

        self._anim_in = QPropertyAnimation(self, b"geometry")
        self._anim_in.setDuration(350)
        self._anim_in.setEasingCurve(QEasingCurve.OutCubic)

        self._anim_out = QPropertyAnimation(self, b"geometry")
        self._anim_out.setDuration(280)
        self._anim_out.setEasingCurve(QEasingCurve.InCubic)
        self._anim_out.finished.connect(self._on_anim_out_done)

        # Persistent timer so it's not garbage-collected
        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setSingleShot(True)
        self._dismiss_timer.setInterval(duration)
        self._dismiss_timer.timeout.connect(self._animate_out)

        QTimer.singleShot(50, self._animate_in)

    def _get_pos(self):
        """Position message at the center of the parent window, or screen."""
        if self.parentWidget():
            p = self.parentWidget()
            g_pos = p.mapToGlobal(p.rect().topLeft())
            x = g_pos.x() + (p.width() - self.width()) // 2
            y = g_pos.y() + (p.height() - self.height()) // 2
            return x, y
        else:
            from PySide6.QtWidgets import QApplication
            s = QApplication.primaryScreen().availableGeometry()
            return s.center().x() - self.width() // 2, s.center().y() - self.height() // 2

    def _animate_in(self):
        x_final, y_final = self._get_pos()
        final_rect = QRect(x_final, y_final, self.width(), self.height())
        
        self.setGeometry(final_rect)
        self.setWindowOpacity(0.0)
        self.show()
        self.raise_()
        
        self._fade_in = QPropertyAnimation(self, b"windowOpacity")
        self._fade_in.setDuration(300)
        self._fade_in.setStartValue(0.0)
        self._fade_in.setEndValue(1.0)
        self._fade_in.start()
        
        # Start persistent dismiss timer
        self._dismiss_timer.start()

    def _animate_out(self):
        if not self.isVisible():
            return
            
        self._fade_out = QPropertyAnimation(self, b"windowOpacity")
        self._fade_out.setDuration(250)
        self._fade_out.setStartValue(self.windowOpacity())
        self._fade_out.setEndValue(0.0)
        self._fade_out.finished.connect(self._on_anim_out_done)
        self._fade_out.start()

    def _on_anim_out_done(self):
        self.close()
        if self._on_closed:
            self._on_closed()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None


# ======================= VALHALLA MESSAGE WRAPPER =======================
def _val_msg_show_next():
    """Pop next item from queue and show it."""
    global _VAL_MSG_ACTIVE
    if not _VAL_MSG_QUEUE:
        _VAL_MSG_ACTIVE = None
        return
    parent, title, text, kind = _VAL_MSG_QUEUE.pop(0)

    def on_closed():
        global _VAL_MSG_ACTIVE
        _VAL_MSG_ACTIVE = None
        QTimer.singleShot(120, _val_msg_show_next)

    msg = ValhallaMessage(title, text, parent, kind, duration=3000, on_closed=on_closed)
    _VAL_MSG_ACTIVE = msg
    msg.show()


def VAL_MSG(parent, title, text, kind="info"):
    """Queue-based animated message popup — one at a time."""
    _VAL_MSG_QUEUE.append((parent, title, text, kind))
    if _VAL_MSG_ACTIVE is None:
        _val_msg_show_next()


# ======================= VALHALLA INPUT DIALOG =======================
class ValhallaInputDialog(QDialog):
    """Custom frameless input dialog matching Valhalla's theme."""
    def __init__(self, title, label_text, items, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(360, 200)
        self._drag_pos = None
        
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        
        frame = QWidget(self)
        frame.setObjectName("val_input_frame")
        frame.setStyleSheet("""
            QWidget#val_input_frame {
                background: rgba(10,10,10,0.97);
                border-radius: 14px;
                border: 1.5px solid #ff7a18;
            }
        """)
        outer.addWidget(frame)
        
        main = QVBoxLayout(frame)
        main.setContentsMargins(22, 16, 22, 14)
        main.setSpacing(10)
        
        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet("color:#ff7a18; font-size:14px; font-weight:900; letter-spacing:2px; text-transform:uppercase; background:transparent;")
        main.addWidget(lbl_title)
        
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background:#ff7a18; max-height:1px; border:none; margin:0 16px;")
        main.addWidget(sep)
        
        lbl_msg = QLabel(label_text)
        lbl_msg.setStyleSheet("color:rgba(255,255,255,0.90); font-size:13px; font-weight:600; background:transparent;")
        main.addWidget(lbl_msg)
        
        self.combo = QComboBox()
        self.combo.addItems(items)
        self.combo.setStyleSheet("""
            QComboBox {
                background: #151515;
                color: white;
                border: 1px solid #ff7a18;
                border-radius: 6px;
                padding: 4px 8px;
                font-size: 13px;
                font-weight: 600;
            }
            QComboBox::drop-down { border: none; }
        """)
        main.addWidget(self.combo)
        
        main.addStretch()
        
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        
        btn_cancel = QPushButton("CANCEL")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedHeight(30)
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setStyleSheet("""
            QPushButton {
                border-radius:6px; background:transparent; border:1px solid rgba(255,255,255,0.2);
                color:white; font-size:11px; font-weight:bold; letter-spacing:1px;
            }
            QPushButton:hover { background:rgba(255,255,255,0.1); }
        """)
        
        btn_ok = QPushButton("OK")
        btn_ok.setCursor(Qt.PointingHandCursor)
        btn_ok.setFixedHeight(30)
        btn_ok.clicked.connect(self.accept)
        btn_ok.setStyleSheet("""
            QPushButton {
                border-radius:6px; background:#ff7a18;
                color:black; font-size:11px; font-weight:bold; letter-spacing:1px;
            }
            QPushButton:hover { background:white; }
        """)
        
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_ok)
        main.addLayout(btn_row)

    def get_selected(self):
        return self.combo.currentText()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self._drag_pos = None






# ======================= CLICKABLE LABEL =======================
class ClickableLabel(QLabel):
    clicked = Signal()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


# ======================= GAMES HUB PAGE =======================
class GamesHubPage(QWidget):
    run_requested = Signal(str)

    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir

        main = QVBoxLayout(self)
        main.setContentsMargins(28, 20, 28, 20)
        main.setSpacing(12)

        # ✅ Title
        title = QLabel("GAMES")
        title.setStyleSheet("color:white; font-size:32px; font-weight:950;")
        main.addWidget(title, 0, Qt.AlignHCenter)

        subtitle = QLabel("Select an option ✅")
        subtitle.setStyleSheet("color:rgba(255,255,255,0.70); font-size:12px; font-weight:650;")
        main.addWidget(subtitle, 0, Qt.AlignHCenter)

        main.addSpacing(20)

        # ✅ Cards Row
        row = QHBoxLayout()
        row.setSpacing(18)

        def make_card(icon_name, big, small):
            card = ClickableCard()
            card.setCursor(Qt.PointingHandCursor)
            card.setFixedSize(260, 250)
            card.setStyleSheet("""
                QFrame{
                    border-radius:18px;
                    background:rgba(0,0,0,0.30);
                    border:1px solid rgba(255,255,255,0.10);
                }
                QFrame:hover{
                    background:rgba(255,255,255,0.06);
                    border:1px solid rgba(255,255,255,0.18);
                }
            """)

            v = QVBoxLayout(card)
            v.setContentsMargins(18, 18, 18, 18)
            v.setSpacing(8)

            icon = QLabel()
            icon.setAlignment(Qt.AlignCenter)
            icon.setFixedHeight(90)

            path = os.path.join(self.assets_dir, icon_name)
            if os.path.exists(path):
                icon.setPixmap(QIcon(path).pixmap(70, 70))
            else:
                icon.setText("❌")
                icon.setStyleSheet("color:white; font-size:20px; font-weight:900;")

            v.addWidget(icon)

            big_lbl = QLabel(big)
            big_lbl.setAlignment(Qt.AlignCenter)
            big_lbl.setStyleSheet("color:rgb(220,0,0); font-size:20px; font-weight:950;")
            v.addWidget(big_lbl)

            small_lbl = QLabel(small)
            small_lbl.setAlignment(Qt.AlignCenter)
            small_lbl.setWordWrap(True)
            small_lbl.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px; font-weight:650;")
            v.addWidget(small_lbl)

            v.addStretch(1)
            return card

        self.card_games = make_card(
            "games_icon.png",
            "GAMES",
            "Best setting and config to get better performance"
        )

        self.card_boost = make_card(
            "boost_icon.png",
            "RUN SUPER OPTMIZE",
            "Apply strong performance tweaks"
        )

        row.addStretch(1)
        row.addWidget(self.card_games)
        row.addWidget(self.card_boost)
        row.addStretch(1)

        main.addLayout(row)

        # ✅ Game Images Carousel List
        self.game_images = [
            # Page 1
            "where winds meet.png",
            "valorant.png",
            "GTA5.png",

            # Page 2
            "league of legends.png",
            "fortnite.png",
            "minecraft.png",

            # Page 3+
            "apex.png",
            "cs2.jpg",
            "pung.jpg",
            "bloodstrike.png",

            # Last
            "dota 2.jpg"
        ]

        # ✅ Events
        self.card_boost.clicked.connect(self.run_super_optimize)

    def run_super_optimize(self):
        dlg = SuperOptimizeDialog(self)
        dlg.exec()


# ======================= GAMES PAGE (NEW UI) =======================
# ======================= GAME POSTER =======================
class GamePoster(QPushButton):
    def __init__(self, img_path: str):
        super().__init__()
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(200, 270)
        self.setStyleSheet("""
            QPushButton{
                border-radius:18px;
                background:rgba(0,0,0,0.25);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.22);
                background:rgba(255,255,255,0.05);
            }
        """)

        if os.path.exists(img_path):
            self.setIcon(QIcon(img_path))
            self.setIconSize(QSize(200, 270))


# ======================= GAMES BROWSER =======================
class GamesBrowser(QWidget):
    game_selected = Signal(str)
    back_to_hub = Signal()

    def __init__(self, assets_dir: str):
        super().__init__()
        self.assets_dir = assets_dir
        self.index = 0
        self.page_size = 3

        # ✅ مصدر الحقيقة الواحد (الترتيب هنا بيتعرض)
        self.games = [
            ("Where Winds Meet", "where winds meet.png"),
            ("Valorant", "valorant.png"),
            ("GTA 5", "GTA5.png"),

            ("League of Legends", "league of legends.png"),
            ("Fortnite", "fortnite.png"),
            ("Minecraft", "minecraft.png"),

            ("Apex Legends", "apex.png"),
            ("CS2", "cs2.jpg"),
            ("PUBG", "pung.jpg"),

            ("BloodStrike", "bloodstrike.png"),
            ("Dota 2", "dota 2.jpg"),
        ]

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # ================== Posters Row ==================
        self.row = QHBoxLayout()
        self.row.setSpacing(18)
        lay.addLayout(self.row)

        # ================== Buttons Row ==================
        btns = QHBoxLayout()
        btns.setSpacing(12)

        self.btn_back = QPushButton("◀ PREV")
        self.btn_next = QPushButton("NEXT ▶")
        self.btn_hub = QPushButton("⬅ HUB")

        for b in (self.btn_back, self.btn_next, self.btn_hub):
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedSize(140, 34)
            b.setStyleSheet("""
                QPushButton{
                    border-radius:12px;
                    background:rgba(0,0,0,0.35);
                    border:1px solid rgba(255,0,0,0.50);
                    color:rgb(220,0,0);
                    font-size:12px;
                    font-weight:900;
                }
                QPushButton:hover{
                    background:rgba(120,0,0,0.55);
                    border:1px solid rgba(255,0,0,0.75);
                    color:rgb(255,60,60);
                }
                QPushButton:disabled{
                    color:rgba(255,255,255,0.25);
                    border:1px solid rgba(255,255,255,0.08);
                    background:rgba(0,0,0,0.18);
                }
            """)

        btns.addWidget(self.btn_hub)
        btns.addStretch(1)
        btns.addWidget(self.btn_back)
        btns.addWidget(self.btn_next)
        btns.addStretch(1)

        lay.addSpacing(6)
        lay.addLayout(btns)

        # events
        self.btn_back.clicked.connect(self.prev_page)
        self.btn_next.clicked.connect(self.next_page)
        self.btn_hub.clicked.connect(self.back_to_hub.emit)

        self.refresh()

    def clear_row(self):
        while self.row.count():
            item = self.row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def refresh(self):
        print("🔥 THIS IS THE ACTIVE GAMES RENDER FUNCTION 🔥")
        self.clear_row()

        slice_games = self.games[self.index:self.index + self.page_size]

        self.row.addStretch(1)

        for name, img in slice_games:
            img_path = os.path.join(self.assets_dir, img)
            print(f"Loading: {img} → {img_path}")
            poster = GamePoster(img_path)
            poster.clicked.connect(lambda _, n=name: self.game_selected.emit(n))
            self.row.addWidget(poster)

        self.row.addStretch(1)

        self.btn_back.setEnabled(self.index > 0)
        self.btn_next.setEnabled(self.index + self.page_size < len(self.games))

    def next_page(self):
        if self.index + self.page_size < len(self.games):
            self.index += self.page_size
            self.refresh()

    def prev_page(self):
        if self.index > 0:
            self.index -= self.page_size
            self.refresh()


# ======================= GAME SETTINGS UI =======================
class GameSettingsUI(QWidget):
    back_requested = Signal()
    run_requested = Signal(str)

    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir
        self.current_game = ""

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        self.title = QLabel("GAME SETTINGS")
        self.title.setStyleSheet("color:white; font-size:26px; font-weight:950;")
        lay.addWidget(self.title)

        self.desc = QLabel("Best settings & configs to get better performance ✅")
        self.desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px; font-weight:650;")
        lay.addWidget(self.desc)

        lay.addSpacing(10)

        box = QFrame()
        box.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.25);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        b = QVBoxLayout(box)
        b.setContentsMargins(16, 14, 16, 14)
        b.setSpacing(10)

        self.game_label = QLabel("Game: -")
        self.game_label.setStyleSheet("color:white; font-size:15px; font-weight:900;")
        b.addWidget(self.game_label)

        self.btn_apply = launch_btn("APPLY BEST CONFIG")
        b.addWidget(self.btn_apply)

        self.btn_apply.clicked.connect(self.apply_game_config)

        lay.addWidget(box)
        lay.addStretch(1)

        bottom = QHBoxLayout()
        bottom.addStretch(1)

        back_btn = action_btn("⬅ Back")
        back_btn.clicked.connect(self.back_requested.emit)

        bottom.addWidget(back_btn)
        lay.addLayout(bottom)

    def load_game(self, game_name: str):
        self.current_game = game_name
        self.title.setText(f"{game_name.upper()} SETTINGS")
        self.game_label.setText(f"Game: {game_name}")

    def apply_game_config(self):
        # ✅ مثال: لكل لعبة ملف مختلف
        # انت بعدين هتعمل ملفات configs/scripts لكل لعبة
        mapping = {
            "Where Winds Meet": "wherewindsmeet.ps1",
            "Valorant": "valorant.ps1",
            "Minecraft": "minecraft.ps1",
            "Fortnite": "fortnite.ps1",
        }

        script_name = mapping.get(self.current_game)
        if not script_name:
            VAL_MSG(self, "VALHALLA", f"No script linked for:\n{self.current_game}", "warning")
            return

        script_path = os.path.join(self.scripts_dir, script_name)
        self.run_requested.emit(script_path)


# ======================= GPU PAGE =======================
class GPUPage(QWidget):
    run_requested = Signal(str)

    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea{
                background:transparent;
                border:none;
            }
            QScrollBar:vertical{
                background:transparent;
                width:10px;
                margin:6px 2px 6px 2px;
                border:none;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.20);
                border-radius:5px;
                min-height:40px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.30);
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical{
                height:0px;
                background:transparent;
            }
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical{
                background:transparent;
            }
        """)

        page = QWidget()
        page.setStyleSheet("background:transparent;")
        scroll.viewport().setStyleSheet("background:transparent;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 16, 22, 16)
        lay.setSpacing(8)

        title = QLabel("GPU Optimize")
        title.setStyleSheet("color:white; font-size:24px; font-weight:900;")
        lay.addWidget(title)

        desc = QLabel(
            "In this section, we will remove old drivers, clean GPU cache, optimize your graphics settings, "
            "apply safe tweaks, and help your GPU run at maximum performance with lower temperature."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:10px;")
        lay.addWidget(desc)

        lay.addSpacing(12)

        # ✅ Buttons
        self.btn_gpu_cleaner = action_btn("GPU Cleaner")
        self.btn_backup_cleaner = action_btn("Backup Cleaner")
        self.btn_restore_point_cleaner = action_btn("Win Backup-Restore Point Cleaner")

        row = QHBoxLayout()
        row.setSpacing(10)
        row.addWidget(self.btn_gpu_cleaner)
        row.addWidget(self.btn_backup_cleaner)

        lay.addLayout(row)
        lay.addWidget(self.btn_restore_point_cleaner)

        self.btn_boost_gpu = action_btn("Boost GPU")
        lay.addWidget(self.btn_boost_gpu)

        amd_soon = QLabel("AMD GPU Options (Soon ✅)")
        amd_soon.setStyleSheet("color:rgba(255,255,255,0.65); font-size:12px; font-weight:700;")
        lay.addWidget(amd_soon)

        amd_note = QLabel("Ask for higher boost: contact Hessen ✅")
        amd_note.setStyleSheet("color:rgba(255,255,255,0.55); font-size:11px; font-weight:600;")
        lay.addWidget(amd_note)

        lay.addSpacing(14)

        # ✅ Overclock section
        self.btn_overclock = action_btn("Overclock (Watch the tutorial)")
        lay.addWidget(self.btn_overclock)

        # ✅ Tutorial panel (Hidden)
        self.tutorial_panel = QFrame()
        self.tutorial_panel.setVisible(False)
        self.tutorial_panel.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        t_lay = QVBoxLayout(self.tutorial_panel)
        t_lay.setContentsMargins(14, 12, 14, 12)
        t_lay.setSpacing(10)

        tutorial_title = QLabel("Overclock Tutorial")
        tutorial_title.setStyleSheet("color:white; font-size:14px; font-weight:900;")
        t_lay.addWidget(tutorial_title)

        # ✅ images (1G and 2G - Clickable)
        self.img_1g = ClickableLabel()
        self.img_1g.setFixedHeight(140)
        self.img_1g.setAlignment(Qt.AlignCenter)
        self.img_1g.setCursor(Qt.PointingHandCursor)
        self.img_1g.setStyleSheet("""
            QLabel{
                border-radius:12px;
                border:1px solid rgba(255,255,255,0.10);
                background:rgba(0,0,0,0.25);
            }
        """)
        self.img_1g.clicked.connect(lambda: self.open_image_popup("1G.png"))

        self.img_2g = ClickableLabel()
        self.img_2g.setFixedHeight(140)
        self.img_2g.setAlignment(Qt.AlignCenter)
        self.img_2g.setCursor(Qt.PointingHandCursor)
        self.img_2g.setStyleSheet("""
            QLabel{
                border-radius:12px;
                border:1px solid rgba(255,255,255,0.10);
                background:rgba(0,0,0,0.25);
            }
        """)
        self.img_2g.clicked.connect(lambda: self.open_image_popup("2G.png"))

        # ✅ Load and display images
        p1 = os.path.join(self.assets_dir, "1G.png")
        p2 = os.path.join(self.assets_dir, "2G.png")

        if os.path.exists(p1):
            self.img_1g.setPixmap(QIcon(p1).pixmap(260, 150))

        if os.path.exists(p2):
            self.img_2g.setPixmap(QIcon(p2).pixmap(260, 150))

        # ✅ Add images to horizontal layout
        row = QHBoxLayout()
        row.setSpacing(10)
        row.addWidget(self.img_1g)
        row.addWidget(self.img_2g)

        t_lay.addLayout(row)

        # ✅ note under image
        self.note = QLabel("✅ You can use DDU")
        self.note.setStyleSheet("color:rgba(0,255,0,0.75); font-size:12px; font-weight:800;")
        t_lay.addWidget(self.note)

        t_lay.addSpacing(14)

        # ---------- 3G ----------
        img3 = QPushButton()
        img3.setCursor(Qt.PointingHandCursor)
        img3.setFixedHeight(190)
        img3.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.20);
                background:rgba(255,255,255,0.04);
            }
        """)

        img3_path = os.path.join(self.assets_dir, "3G.png")
        if os.path.exists(img3_path):
            img3.setIcon(QIcon(img3_path))
            img3.setIconSize(QSize(600, 190))
        
        t_lay.addWidget(img3)

        note3 = QLabel("You can use DDU ✅")
        note3.setStyleSheet("color:rgba(255,255,255,0.55); font-size:11px; font-weight:600;")
        t_lay.addWidget(note3)

        # ✅ click -> open image big
        img3.clicked.connect(lambda: self.open_image("3G.png"))

        lay.addWidget(self.tutorial_panel)

        lay.addSpacing(14)

        # ✅ NVIDIA App Settings Button
        self.btn_nvidia = action_btn("NVIDIA App Settings")
        lay.addWidget(self.btn_nvidia)

        # ✅ NVIDIA Panel (Hidden)
        self.nvidia_panel = QFrame()
        self.nvidia_panel.setVisible(False)
        self.nvidia_panel.setStyleSheet("""
            QFrame{
                border-radius:12px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        np = QVBoxLayout(self.nvidia_panel)
        np.setContentsMargins(14, 12, 14, 12)
        np.setSpacing(10)

        title_nv = QLabel("Choose NVIDIA Profile")
        title_nv.setStyleSheet("color:white; font-size:14px; font-weight:800;")
        np.addWidget(title_nv)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.btn_p1 = action_btn("Profile 1 (Recommended)")
        self.btn_p2 = action_btn("Profile 2")

        row.addWidget(self.btn_p1)
        row.addWidget(self.btn_p2)

        np.addLayout(row)

        # thumbnails row
        thumbs = QHBoxLayout()
        thumbs.setSpacing(10)

        self.nv_thumb1 = QLabel()
        self.nv_thumb2 = QLabel()
        for t in [self.nv_thumb1, self.nv_thumb2]:
            t.setFixedSize(160, 90)
            t.setStyleSheet("""
                QLabel{
                    border-radius:10px;
                    border:1px solid rgba(255,255,255,0.10);
                    background:rgba(0,0,0,0.20);
                }
            """)
            t.setAlignment(Qt.AlignCenter)

        thumbs.addWidget(self.nv_thumb1)
        thumbs.addWidget(self.nv_thumb2)
        np.addLayout(thumbs)

        lay.addWidget(self.nvidia_panel)

        # ✅ Profile Gallery (shows on profile select)
        self.profile_gallery = QFrame()
        self.profile_gallery.setVisible(False)
        self.profile_gallery.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.18);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)

        pg = QVBoxLayout(self.profile_gallery)
        pg.setContentsMargins(12, 12, 12, 12)
        pg.setSpacing(10)

        self.profile_title = QLabel("Profile Images")
        self.profile_title.setStyleSheet("color:white; font-size:13px; font-weight:800;")
        pg.addWidget(self.profile_title)

        self.profile_row = QHBoxLayout()
        self.profile_row.setSpacing(10)
        pg.addLayout(self.profile_row)

        lay.addWidget(self.profile_gallery)

        # ================= NVIDIA APP SETTINGS (INSIDE GPU TAB) =================
        lay.addSpacing(20)

        nvidia_title = QLabel("NVIDIA App Settings (Recommended)")
        nvidia_title.setStyleSheet("color:white; font-size:14px; font-weight:800;")
        lay.addWidget(nvidia_title)

        nvidia_desc = QLabel("Click any image to open it in full size ✅")
        nvidia_desc.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px;")
        lay.addWidget(nvidia_desc)

        grid_box = QFrame()
        grid_box.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.18);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)
        grid_lay = QVBoxLayout(grid_box)
        grid_lay.setContentsMargins(12, 12, 12, 12)
        grid_lay.setSpacing(10)

        images = [
            "1Na (1).png", "1Na (2).png", "1Na (3).png",
            "1Na (4).png", "1Na (5).png", "1Na (6).png",
            "1Na (7).png", "1Na (8).png", "1Na (9).png",
        ]

        # 3 per row
        row = None
        for i, img in enumerate(images):
            if i % 3 == 0:
                row = QHBoxLayout()
                row.setSpacing(10)
                grid_lay.addLayout(row)

            btn = QPushButton()
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(190, 105)
            btn.setStyleSheet("""
                QPushButton{
                    border-radius:14px;
                    background:rgba(0,0,0,0.22);
                    border:1px solid rgba(255,255,255,0.10);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.20);
                    background:rgba(255,255,255,0.04);
                }
            """)

            img_path = os.path.join(self.assets_dir, img)
            btn.setIcon(QIcon(img_path))
            btn.setIconSize(QSize(190, 105))

            btn.clicked.connect(lambda _, x=img: self.open_any_image(x))
            row.addWidget(btn)

        lay.addWidget(grid_box)
        lay.addStretch(1)

        scroll.setWidget(page)
        main_lay.addWidget(scroll)

        # ✅ Events & Button Connections
        self.btn_gpu_cleaner.clicked.connect(
            lambda: self.window().open_terminal_tool("gpu cpu win cleaner.ps1", "GPU Cleaner")
        )
        self.btn_backup_cleaner.clicked.connect(
            lambda: self.window().open_terminal_tool("win backup-restor point cleaner.cmd", "Backup Cleaner")
        )
        self.btn_restore_point_cleaner.clicked.connect(
            lambda: self.window().open_terminal_tool("restore backup cleaaner.ps1", "Restore Cleaner")
        )
        self.btn_boost_gpu.clicked.connect(
            lambda: self.window().open_terminal_tool("VALHALLA_Extra_Gaming_Tweaks.ps1", "Extra Gaming Tweaks")
        )
        self.btn_overclock.clicked.connect(self.toggle_tutorial)
        
        self.btn_nvidia.clicked.connect(self.toggle_nvidia_panel)
        
        self.btn_p1.clicked.connect(
            lambda: self.window().open_terminal_tool("Profile1.ps1", "Profile 1 - Apply")
        )
        self.btn_p2.clicked.connect(
            lambda: self.window().open_terminal_tool("Profile2.ps1", "Profile 2 - Apply")
        )
        self.btn_p2.clicked.connect(lambda: self.open_profile_images(2))
        
        self.load_profile_thumbs()

    def run(self, filename: str):
        script_path = os.path.join(self.scripts_dir, filename)
        self.run_requested.emit(script_path)

    def toggle_tutorial(self):
        self.tutorial_panel.setVisible(not self.tutorial_panel.isVisible())

    def open_image_popup(self, filename: str):
        img_path = os.path.join(self.assets_dir, filename)

        if not os.path.exists(img_path):
            VAL_MSG(self, "VALHALLA", f"Image not found: {filename}", "warning")
            return

        ImagePopup(img_path, self, f"VALHALLA - {filename.replace('.png','')}").exec()

    def open_image(self, img_name: str):
        path = os.path.join(self.assets_dir, img_name)
        if not os.path.exists(path):
            VAL_MSG(self, "VALHALLA", f"Image not found: {img_name}", "warning")
            return

        ImagePopup(path, self).exec()

    def open_preview_image(self, img_name: str):
        path = os.path.join(self.assets_dir, img_name)
        if not os.path.exists(path):
            VAL_MSG(self, "VALHALLA", f"Image not found: {img_name}", "warning")
            return

        ImagePopup(path, self).exec()

    def toggle_nvidia_panel(self):
        self.nvidia_panel.setVisible(not self.nvidia_panel.isVisible())

    def open_any_image(self, img_name: str):
        path = os.path.join(self.assets_dir, img_name)

        if not os.path.exists(path):
            VAL_MSG(self, "VALHALLA", f"❌ Image not found:\n{img_name}", "warning")
            return

        ImagePopup(path, self).exec()

    def open_game_settings(self, game_name: str):
        # ✅ Game pages router
        if game_name.lower() == "where winds meet":
            dlg = WhereWindsMeetDialog(self, assets_dir=self.assets_dir, scripts_dir=self.scripts_dir)
            dlg.exec()
        elif game_name.lower() == "valorant":
            dlg = ValorantDialog(self.assets_dir, self)
            dlg.exec()
            return
        else:
            VAL_MSG(self, "VALHALLA", f"{game_name}\n\nComing Soon ✅", "info")

    def load_profile_thumbs(self):
        # بس Thumbnail صورة واحدة من كل بروفايل
        p1 = os.path.join(self.assets_dir, "55 (1).png")
        p2 = os.path.join(self.assets_dir, "44 (1).png")

        if os.path.exists(p1):
            self.nv_thumb1.setPixmap(QIcon(p1).pixmap(260, 150))
        else:
            self.nv_thumb1.setText("Not Found")

        if os.path.exists(p2):
            self.nv_thumb2.setPixmap(QIcon(p2).pixmap(260, 150))
        else:
            self.nv_thumb2.setText("Not Found")

    def open_profile_images(self, profile_num: int):
        # Profile 1 -> 55 (...) , Profile 2 -> 44 (...)
        if profile_num == 1:
            imgs = [f"55 ({i}).png" for i in range(1, 5)]
            title = "NVIDIA Profile 1 (Recommended)"
        else:
            imgs = [f"44 ({i}).png" for i in range(1, 5)]
            title = "NVIDIA Profile 2"

        dlg = QDialog(self)
        dlg.setWindowTitle(title)
        dlg.setFixedSize(900, 520)
        dlg.setStyleSheet("background:#111;")

        v = QVBoxLayout(dlg)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(10)

        header = QLabel(title)
        header.setStyleSheet("color:white; font-size:16px; font-weight:800;")
        v.addWidget(header)

        grid_box = QFrame()
        grid_box.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.20);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        grid_lay = QVBoxLayout(grid_box)
        grid_lay.setContentsMargins(12, 12, 12, 12)
        grid_lay.setSpacing(10)

        row = None
        for i, img in enumerate(imgs):
            if i % 2 == 0:
                row = QHBoxLayout()
                row.setSpacing(10)
                grid_lay.addLayout(row)

            btn = QPushButton()
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(420, 200)
            btn.setStyleSheet("""
                QPushButton{
                    border-radius:14px;
                    background:rgba(0,0,0,0.25);
                    border:1px solid rgba(255,255,255,0.12);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.25);
                    background:rgba(255,255,255,0.04);
                }
            """)

            img_path = os.path.join(self.assets_dir, img)
            if os.path.exists(img_path):
                btn.setIcon(QIcon(img_path))
                btn.setIconSize(QSize(420, 200))
            else:
                btn.setText("Not Found")

            btn.clicked.connect(lambda _, x=img: self.open_preview_image(x))
            row.addWidget(btn)

        v.addWidget(grid_box, 1)
        dlg.exec()

    def show_profile(self, profile_num: int):
        # امسح اللي موجود
        while self.profile_row.count():
            item = self.profile_row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        if profile_num == 1:
            imgs = ["55 (1).png", "55 (2).png", "55 (3).png", "55 (4).png"]
            self.profile_title.setText("Profile 1 (Recommended) ✅")
        else:
            imgs = ["44 (1).png", "44 (2).png", "44 (3).png", "44 (4).png"]
            self.profile_title.setText("Profile 2 ✅")

        for img in imgs:
            path = os.path.join(self.assets_dir, img)

            btn = QPushButton()
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(180, 110)
            btn.setStyleSheet("""
                QPushButton{
                    border-radius:14px;
                    background:rgba(0,0,0,0.22);
                    border:1px solid rgba(255,255,255,0.10);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.20);
                    background:rgba(255,255,255,0.04);
                }
            """)

            if os.path.exists(path):
                btn.setIcon(QIcon(path))
                btn.setIconSize(QSize(180, 110))
            else:
                btn.setText("Not Found")

            btn.clicked.connect(lambda _, x=img: self.open_any_image(x))
            self.profile_row.addWidget(btn)

        self.profile_gallery.setVisible(True)


# ======================= NVIDIA APP SETTINGS PAGE =======================
class NvidiaAppSettingsPage(QWidget):
    def __init__(self, assets_dir: str):
        super().__init__()
        self.assets_dir = assets_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(10)

        title = QLabel("NVIDIA App Settings")
        title.setStyleSheet("color:white; font-size:26px; font-weight:800;")
        lay.addWidget(title)

        desc = QLabel("Recommended NVIDIA App settings for best FPS, latency and stability.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        lay.addSpacing(10)

        # ✅ Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea{ border:none; background:transparent; }
            QScrollBar:vertical{
                background:rgba(0,0,0,0.15);
                width:10px;
                margin:2px;
                border-radius:5px;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.20);
                border-radius:5px;
                min-height:24px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.32);
            }
        """)
        lay.addWidget(scroll, 1)

        container = QWidget()
        grid = QHBoxLayout(container)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        # ✅ inner layout
        inner = QVBoxLayout()
        inner.setSpacing(12)

        # ✅ images list
        images = [
            "1Na (1).png", "1Na (2).png", "1Na (3).png",
            "1Na (4).png", "1Na (5).png", "1Na (6).png",
            "1Na (7).png", "1Na (8).png", "1Na (9).png",
        ]

        # ✅ show images (3 per row)
        row = None
        for i, img in enumerate(images):
            if i % 3 == 0:
                row = QHBoxLayout()
                row.setSpacing(12)
                inner.addLayout(row)

            btn = QPushButton()
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(220, 120)
            btn.setStyleSheet("""
                QPushButton{
                    border-radius:14px;
                    background:rgba(0,0,0,0.22);
                    border:1px solid rgba(255,255,255,0.10);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.20);
                    background:rgba(255,255,255,0.04);
                }
            """)

            path = os.path.join(self.assets_dir, img)
            btn.setIcon(QIcon(path))
            btn.setIconSize(QSize(220, 120))

            btn.clicked.connect(lambda _, x=img: self.open_image(x))
            row.addWidget(btn)

        inner.addStretch(1)
        grid.addLayout(inner, 1)
        scroll.setWidget(container)

    def open_image(self, img_name: str):
        path = os.path.join(self.assets_dir, img_name)
        if not os.path.exists(path):
            VAL_MSG(self, "VALHALLA", f"Image not found: {img_name}", "warning")
            return

        # ✅ Nice Preview Dialog
        dlg = QDialog(self)
        dlg.setWindowTitle("VALHALLA - NVIDIA App Settings")
        dlg.setFixedSize(900, 520)
        dlg.setStyleSheet("background:#111;")

        v = QVBoxLayout(dlg)
        v.setContentsMargins(10, 10, 10, 10)

        label = QLabel()
        label.setAlignment(Qt.AlignCenter)
        label.setPixmap(QIcon(path).pixmap(880, 500))
        v.addWidget(label)

        dlg.exec()


# ======================= GALLERY VIEWER =======================
class GalleryViewer(QDialog):
    def __init__(self, image_paths: list, title="VALHALLA Viewer", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(900, 520)
        self.setStyleSheet("background:#111;")

        self.images = image_paths
        self.idx = 0

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)

        self.btn_prev = QPushButton("◀")
        self.btn_next = QPushButton("▶")

        for b in (self.btn_prev, self.btn_next):
            b.setFixedSize(60, 34)
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton{
                    border-radius:10px;
                    background:rgba(255,255,255,0.10);
                    border:1px solid rgba(255,255,255,0.15);
                    color:white;
                    font-weight:900;
                }
                QPushButton:hover{
                    background:rgba(255,255,255,0.18);
                }
            """)

        self.btn_prev.clicked.connect(self.prev_img)
        self.btn_next.clicked.connect(self.next_img)

        top = QHBoxLayout()
        top.addWidget(self.btn_prev)
        top.addStretch(1)
        top.addWidget(self.btn_next)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.addLayout(top)
        lay.addWidget(self.label, 1)

        self.refresh()

    def refresh(self):
        if not self.images:
            self.label.setText("No Images ❌")
            self.label.setStyleSheet("color:white;")
            return

        path = self.images[self.idx]
        pix = QPixmap(path)
        if pix.isNull():
            self.label.setText("Failed to load image ❌")
            self.label.setStyleSheet("color:white;")
        else:
            self.label.setPixmap(pix.scaled(880, 460, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def prev_img(self):
        if not self.images:
            return
        self.idx = (self.idx - 1) % len(self.images)
        self.refresh()

    def next_img(self):
        if not self.images:
            return
        self.idx = (self.idx + 1) % len(self.images)
        self.refresh()


# ======================= SPECS PAGE =======================
class SpecsPage(QWidget):
    def __init__(self, assets_dir: str):
        super().__init__()
        self.assets_dir = assets_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        title = QLabel("Specs / FPS Tips")
        title.setStyleSheet("color:white; font-size:26px; font-weight:900;")
        lay.addWidget(title)

        desc = QLabel(
            "Do these steps to get more FPS and better performance in Windows, Discord, and Browsers."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        lay.addSpacing(10)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_bonus = action_btn("Bonus FPS")
        self.btn_discord = action_btn("Discord Setup")
        self.btn_browser = action_btn("Browser Setup")

        self.btn_bonus.setFixedHeight(42)
        self.btn_discord.setFixedHeight(42)
        self.btn_browser.setFixedHeight(42)

        btn_row.addWidget(self.btn_bonus)
        btn_row.addWidget(self.btn_discord)
        btn_row.addWidget(self.btn_browser)

        lay.addLayout(btn_row)

        # Notes
        note = QLabel("⚠️ Browser Setup: make sure you turn these options OFF ✅")
        note.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px; font-weight:650;")
        lay.addWidget(note)

        lay.addSpacing(10)

        # Scroll images container
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("""
            QScrollArea{
                border:none;
                background:transparent;
            }
            QScrollBar:vertical{
                background:rgba(0,0,0,0.15);
                width:8px;
                border-radius:4px;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.25);
                border-radius:4px;
                min-height:30px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.40);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical{
                height:0px;
            }
        """)
        lay.addWidget(self.scroll, 1)

        self.container = QWidget()
        self.v = QVBoxLayout(self.container)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)

        self.scroll.setWidget(self.container)

        # Events
        self.btn_bonus.clicked.connect(lambda: self.load_section("bonus"))
        self.btn_discord.clicked.connect(lambda: self.load_section("discord"))
        self.btn_browser.clicked.connect(lambda: self.load_section("browser"))

        # default
        self.load_section("bonus")

    def clear_images(self):
        while self.v.count():
            item = self.v.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def make_img_btn(self, img_path: str):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(220)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.22);
                background:rgba(255,255,255,0.05);
            }
        """)

        if os.path.exists(img_path):
            btn.setIcon(QIcon(img_path))
            btn.setIconSize(QSize(840, 220))
        else:
            btn.setText("Not Found")

        btn.clicked.connect(lambda: ImagePreview(img_path, self).exec())
        return btn

    def load_section(self, section: str):
        self.clear_images()

        if section == "bonus":
            head = QLabel("🔥 Bonus FPS")
            head.setStyleSheet("color:white; font-size:14px; font-weight:900;")
            self.v.addWidget(head)

            # ✅ غيّر أسماء الصور هنا لما تبعتلي الأسماء النهائية
            imgs = ["s (1).png", "s (2).png", "s (3).png", "s (4).png", "s (5).png"]

        elif section == "discord":
            head = QLabel("🎧 Discord Setup")
            head.setStyleSheet("color:white; font-size:14px; font-weight:900;")
            self.v.addWidget(head)

            imgs = ["game overlay off.png", "image.png", "on off.png", "turn this off.png"]

        else:  # browser
            head = QLabel("🌐 Browser Setup")
            head.setStyleSheet("color:white; font-size:14px; font-weight:900;")
            self.v.addWidget(head)

            tip = QLabel("⚠️ Important: turn these settings OFF ✅")
            tip.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px; font-weight:700;")
            self.v.addWidget(tip)

            imgs = ["b (1).png", "b (2).png", "b (3).png", "b (4).png"]

        for img in imgs:
            path = os.path.join(self.assets_dir, img)
            self.v.addWidget(self.make_img_btn(path))

        self.v.addStretch(1)


# ======================= CPU OPTIMIZER PAGE =======================
class CpuOptimizerPage(QWidget):
    run_requested = Signal(str)

    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir

        # ✅ assistant folder
        self.assistant_dir = os.path.join(self.assets_dir, "assistant")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        title = QLabel("CPU Optimizer")
        title.setStyleSheet("color:white; font-size:26px; font-weight:900;")
        lay.addWidget(title)

        desc = QLabel("BIOS tips + Boost responsiveness + VALHALLA config + CPU tools.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        # ✅ NOTE
        note = QLabel("⚠️ Important: you have to follow the tutorial to make it work ✅")
        note.setStyleSheet("color:rgba(255,255,255,0.75); font-size:11px; font-weight:650;")
        lay.addWidget(note)

        lay.addSpacing(10)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_bios = action_btn("BIOS")
        self.btn_boost = action_btn("Boost")
        self.btn_getcfg = action_btn("Get VALHALLA Config")
        self.btn_apps = action_btn("Apps")

        for b in [self.btn_bios, self.btn_boost, self.btn_getcfg, self.btn_apps]:
            b.setFixedHeight(42)

        btn_row.addWidget(self.btn_bios)
        btn_row.addWidget(self.btn_boost)
        btn_row.addWidget(self.btn_getcfg)
        btn_row.addWidget(self.btn_apps)

        lay.addLayout(btn_row)
        lay.addSpacing(10)

        # ✅ Scroll
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("""
            QScrollArea{ border:none; background:transparent; }
            QScrollBar:vertical{
                background:rgba(0,0,0,0.15);
                width:8px;
                border-radius:4px;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.25);
                border-radius:4px;
                min-height:30px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.40);
            }
        """)
        lay.addWidget(self.scroll, 1)

        self.container = QWidget()
        self.v = QVBoxLayout(self.container)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)
        self.scroll.setWidget(self.container)

        # ✅ Events
        self.btn_bios.clicked.connect(lambda: self.load_section("bios"))
        self.btn_boost.clicked.connect(self.run_boost)
        self.btn_getcfg.clicked.connect(self.copy_valhalla_config)
        self.btn_apps.clicked.connect(self.install_apps)

        # default
        self.load_section("bios")

    def clear_images(self):
        while self.v.count():
            item = self.v.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def make_img_btn(self, img_path: str):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(220)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.22);
                background:rgba(255,255,255,0.05);
            }
        """)

        if os.path.exists(img_path):
            btn.setIcon(QIcon(img_path))
            btn.setIconSize(QSize(840, 220))
        else:
            btn.setText(f"Not Found ❌\n{os.path.basename(img_path)}")

        btn.clicked.connect(lambda: ImagePreview(img_path, self).exec())
        return btn

    def load_section(self, section: str):
        self.clear_images()

        if section == "bios":
            head = QLabel("⚙ BIOS Tips")
            head.setStyleSheet("color:white; font-size:14px; font-weight:900;")
            self.v.addWidget(head)

            # ================= BIOS Note =================
            note = QLabel("⚠️ Above 4G Decoding is required ONLY for GPUs higher than 8GB")
            note.setWordWrap(True)
            note.setStyleSheet("""
                QLabel{
                    color: rgba(255,255,255,0.9);
                    font-size: 12px;
                    font-weight: 800;
                    padding: 8px 12px;
                    border-radius: 8px;
                    background: rgba(255,80,0,0.18);
                    border: 1px solid rgba(255,80,0,0.55);
                }
            """)
            self.v.addWidget(note)

            # ================= BIOS Image Card Function =================
            def bios_image_card(img_name: str):
                btn = QPushButton()
                btn.setCursor(Qt.PointingHandCursor)
                btn.setFixedHeight(160)

                path = os.path.join(self.assets_dir, img_name)
                pix = QPixmap(path)

                btn.setIcon(QIcon(pix))
                btn.setIconSize(QSize(500, 150))

                btn.setStyleSheet("""
                    QPushButton{
                        border-radius:14px;
                        background: rgba(0,0,0,0.35);
                        border: 1px solid rgba(255,255,255,0.12);
                    }
                    QPushButton:hover{
                        border: 1px solid rgba(255,80,0,0.65);
                        background: rgba(255,80,0,0.06);
                    }
                """)

                btn.clicked.connect(lambda: ImagePopup(path, self).exec())
                return btn

            # ================= BIOS Images =================
            self.v.addSpacing(10)
            self.v.addWidget(bios_image_card("gp higher than 8 gb.png"))
            self.v.addWidget(bios_image_card("off1.png"))
            self.v.addWidget(bios_image_card("off2.png"))

            imgs = ["cpu (1).jpg", "cpu (2).jpg", "cpu (3).jpg"]

            for img in imgs:
                path = os.path.join(self.assistant_dir, img)  # ✅ هنا الحل
                self.v.addWidget(self.make_img_btn(path))

        self.v.addStretch(1)

    # ✅ Boost button -> Responsiveness.reg
    def run_boost(self):
        reg_path = os.path.join(self.assistant_dir, "Responsiveness.reg")
        self.run_requested.emit(reg_path)

    # ✅ Get config -> copy BOHRLASSOCFG.INI to Desktop/VALHALLA_CONFIG
    def copy_valhalla_config(self):
        src = os.path.join(self.assistant_dir, "BOHRLASSOCFG.INI")
        desktop = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")
        dst_dir = os.path.join(desktop, "VALHALLA_CONFIG")
        dst_file = os.path.join(dst_dir, "BOHRLASSOCFG.INI")

        try:
            if not os.path.exists(src):
                VAL_MSG(self, "VALHALLA", f"Not Found ❌\n{src}", "warning")
                return

            os.makedirs(dst_dir, exist_ok=True)

            import shutil
            shutil.copy2(src, dst_file)

            VAL_MSG(self, "VALHALLA", "✅ VALHALLA config copied to Desktop\n\nFolder: VALHALLA_CONFIG", "info")
        except Exception as e:
            VAL_MSG(self, "VALHALLA", f"Failed ❌\n{e}", "error")

    # ✅ Apps button -> copy only specific exe files to Desktop/VALHALLA_APPS
    def install_apps(self):
        # Copy only specific CPU apps to Desktop/VALHALLA_APPS (no config files)
        try:
            import shutil
            desktop = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")
            src = self.assistant_dir
            if not os.path.exists(src):
                VAL_MSG(self, "VALHALLA", f"Assistant folder not found: {src}", "warning")
                return

            dst = os.path.join(desktop, "VALHALLA_APPS")
            os.makedirs(dst, exist_ok=True)

            # ✅ Only copy these specific files
            allowed_files = [
                "dpclat.exe",
                "MeasureSleep.exe",
                "processlassosetup64.exe"
            ]

            copied_count = 0
            for filename in allowed_files:
                src_file = os.path.join(src, filename)
                if os.path.exists(src_file):
                    try:
                        shutil.copy2(src_file, os.path.join(dst, filename))
                        copied_count += 1
                    except Exception:
                        continue

            if copied_count > 0:
                VAL_MSG(self, "VALHALLA", f"✅ {copied_count} app(s) copied to Desktop\n\nFolder: VALHALLA_APPS", "info")
            else:
                VAL_MSG(self, "VALHALLA", f"No apps found to copy ⚠️", "warning")
        except Exception as e:
            VAL_MSG(self, "VALHALLA", f"Failed to copy apps: {e}", "error")


# ======================= NVIDIA GUIDE DIALOG =======================
class NvidiaGuideDialog(QDialog):
    def __init__(self, parent=None, assets_dir=None):
        super().__init__(parent)

        self.assets_dir = assets_dir  # ✅ مهم عشان الصور

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        self.resize(720, 420)

        root = QFrame(self)
        root.setStyleSheet("""
            QFrame{
                border-radius:18px;
                background:rgba(0,0,0,0.88);
                border:1px solid rgba(255,255,255,0.14);
            }
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(root)

        inside = QVBoxLayout(root)
        inside.setContentsMargins(18, 16, 18, 16)
        inside.setSpacing(10)

        # ===== Title row =====
        top = QHBoxLayout()
        top.setSpacing(10)

        title = QLabel("NVIDIA Monitor Options")
        title.setStyleSheet("color:white; font-size:18px; font-weight:900;")
        top.addWidget(title)

        top.addStretch(1)

        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(34, 28)
        close_btn.setStyleSheet("""
            QPushButton{
                border:none;
                background:transparent;
                color:rgba(255,255,255,0.75);
                font-size:14px;
                font-weight:900;
            }
            QPushButton:hover{ color:white; }
        """)
        close_btn.clicked.connect(self.close)
        top.addWidget(close_btn)

        inside.addLayout(top)

        desc = QLabel("Follow the guide step by step ✅")
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:12px; font-weight:650;")
        inside.addWidget(desc)

        inside.addSpacing(8)

        # ================= Buttons Row =================
        profiles_row = QHBoxLayout()
        profiles_row.setSpacing(10)

        self.btn_profile1 = QPushButton("Profile 1")
        self.btn_profile2 = QPushButton("Profile 2")
        self.btn_profile3 = QPushButton("Profile 3 (Best Option)")

        for b in [self.btn_profile1, self.btn_profile2, self.btn_profile3]:
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(44)

        inside.addLayout(profiles_row)
        profiles_row.addWidget(self.btn_profile1)
        profiles_row.addWidget(self.btn_profile2)
        profiles_row.addWidget(self.btn_profile3)

        # ✅ Styles
        self.style_normal = """
            QPushButton{
                border-radius:14px;
                background:rgba(255,255,255,0.06);
                border:1px solid rgba(255,255,255,0.12);
                color:white;
                font-size:12px;
                font-weight:800;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """

        self.style_active = """
            QPushButton{
                border-radius:14px;
                background:rgba(0,255,0,0.18);
                border:1px solid rgba(0,255,0,0.55);
                color:white;
                font-size:12px;
                font-weight:900;
            }
            QPushButton:hover{
                background:rgba(0,255,0,0.25);
                border:1px solid rgba(0,255,0,0.75);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """

        # Default styles
        self.btn_profile1.setStyleSheet(self.style_normal)
        self.btn_profile2.setStyleSheet(self.style_normal)
        self.btn_profile3.setStyleSheet(self.style_normal)

        inside.addSpacing(8)

        # ================= Profile View Box =================
        self.profile_box = QFrame()
        self.profile_box.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        pb = QVBoxLayout(self.profile_box)
        pb.setContentsMargins(14, 12, 14, 12)
        pb.setSpacing(10)

        self.profile_title = QLabel("Select a profile ✅")
        self.profile_title.setStyleSheet("color:white; font-size:13px; font-weight:900;")
        pb.addWidget(self.profile_title)

        self.profile_desc = QLabel("Click Profile 1 / 2 / 3 to show settings images here.")
        self.profile_desc.setStyleSheet("color:rgba(255,255,255,0.60); font-size:11px; font-weight:650;")
        self.profile_desc.setWordWrap(True)
        pb.addWidget(self.profile_desc)

        # ✅ Images Row
        self.images_row = QHBoxLayout()
        self.images_row.setSpacing(10)
        pb.addLayout(self.images_row)

        pb.addStretch(1)
        inside.addWidget(self.profile_box, 1)

        # ================= Events =================
        self.btn_profile1.clicked.connect(lambda: self.select_profile(1))
        self.btn_profile2.clicked.connect(lambda: self.select_profile(2))
        self.btn_profile3.clicked.connect(lambda: self.select_profile(3))

        # ✅ Default = Profile 3 highlighted + shown
        self.select_profile(3)

    # ✅ Clear old image widgets
    def clear_images(self):
        while self.images_row.count():
            item = self.images_row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    # ✅ create image thumb button
    def make_img_btn(self, img_name: str):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedSize(300, 150)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.22);
                background:rgba(255,255,255,0.05);
            }
        """)

        if not self.assets_dir:
            btn.setText("assets_dir missing ❌")
            return btn

        path = os.path.join(self.assets_dir, img_name)

        if os.path.exists(path):
            btn.setIcon(QIcon(path))
            btn.setIconSize(QSize(300, 150))
            btn.clicked.connect(lambda: ImagePreview(path, self).exec())
        else:
            btn.setText(f"Not Found ❌\n{img_name}")

        return btn

    def select_profile(self, num: int):
        # ✅ Highlight buttons
        for b in [self.btn_profile1, self.btn_profile2, self.btn_profile3]:
            b.setStyleSheet(self.style_normal)

        if num == 1:
            self.btn_profile1.setStyleSheet(self.style_active)
        elif num == 2:
            self.btn_profile2.setStyleSheet(self.style_active)
        else:
            self.btn_profile3.setStyleSheet(self.style_active)

        # ✅ Show correct data
        self.clear_images()

        if num == 1:
            self.profile_title.setText("Profile 1 ✅")
            self.profile_desc.setText("Make sure DX is 11 not 12 ✅\nApply the setting as the pic.")
            imgs = ["op1.png"]

        elif num == 2:
            self.profile_title.setText("Profile 2 ✅")
            self.profile_desc.setText("Make sure DX is 11 not 12 ✅\nApply the setting as the pic.")
            imgs = ["op2 (1).png", "op2 (2).png"]

        else:
            self.profile_title.setText("Profile 3 (Best Option) ✅")
            self.profile_desc.setText("Make sure DX is 11 not 12 ✅\nApply the setting as the pic.")
            imgs = ["op3 (1).png", "op3 (2).png"]

        for img in imgs:
            self.images_row.addWidget(self.make_img_btn(img))



# ======================= IMAGE GALLERY =======================
class ImageGallery(QWidget):
    def __init__(self, images: list, assets_dir: str, columns=3):
        super().__init__()

        grid = QGridLayout(self)
        grid.setSpacing(18)
        grid.setContentsMargins(14, 14, 14, 14)

        row = col = 0
        for img in images:
            frame = QFrame()
            frame.setStyleSheet("""
                QFrame{
                    background:rgba(0,0,0,0.35);
                    border-radius:14px;
                    border:1px solid rgba(255,255,255,0.10);
                }
            """)

            v = QVBoxLayout(frame)
            v.setContentsMargins(10, 10, 10, 10)

            lbl = QLabel()
            lbl.setAlignment(Qt.AlignCenter)

            path = os.path.join(assets_dir, img)
            if os.path.exists(path):
                pix = QPixmap(path).scaled(
                    320, 180,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                lbl.setPixmap(pix)
            else:
                lbl.setText(img)
                lbl.setStyleSheet("color:white;")

            v.addWidget(lbl)
            grid.addWidget(frame, row, col)

            col += 1
            if col >= columns:
                col = 0
                row += 1


# ======================= VALORANT DIALOG =======================
class ValorantDialog(QDialog):
    def __init__(self, assets_dir: str, parent=None):
        super().__init__(parent)

        self.assets_dir = assets_dir

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(1100, 650)

        # ===== BACKGROUND =====
        bg = QFrame(self)
        bg.setStyleSheet("""
            QFrame{
                background:rgba(10,10,10,0.92);
                border-radius:22px;
                border:1px solid rgba(255,255,255,0.12);
            }
        """)
        bg.setGeometry(0, 0, self.width(), self.height())

        main = QVBoxLayout(bg)
        main.setContentsMargins(22, 18, 22, 18)
        main.setSpacing(12)

        # ===== HEADER =====
        header = QHBoxLayout()

        title = QLabel("VALORANT")
        title.setStyleSheet("color:white; font-size:26px; font-weight:950;")

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(36, 36)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton{
                border:none;
                color:white;
                font-size:18px;
                background:transparent;
            }
            QPushButton:hover{
                color:red;
            }
        """)
        btn_close.clicked.connect(self.close)

        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(btn_close)

        main.addLayout(header)

        # ===== TABS =====
        tabs = QHBoxLayout()
        tabs.setSpacing(14)

        self.btn_game = QPushButton("Game Setting")
        self.btn_color = QPushButton("Color Settings")
        self.btn_low = QPushButton("Low End Config")
        self.btn_stretch = QPushButton("True Stretch")

        for b in (self.btn_game, self.btn_color, self.btn_low, self.btn_stretch):
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton{
                    background:rgba(0,0,0,0.35);
                    border-radius:14px;
                    padding:10px 18px;
                    color:rgba(255,255,255,0.70);
                    font-size:13px;
                    font-weight:900;
                    border:1px solid rgba(255,255,255,0.12);
                }
                QPushButton:checked{
                    background:#1e7f32;
                    color:white;
                    border:1px solid #1e7f32;
                }
            """)

        self.btn_game.setChecked(True)

        tabs.addWidget(self.btn_game)
        tabs.addWidget(self.btn_color)
        tabs.addWidget(self.btn_low)
        tabs.addWidget(self.btn_stretch)
        tabs.addStretch(1)

        main.addLayout(tabs)

        # ===== CONTENT =====
        self.stack = QStackedWidget()

        # ===== Game Settings Tab =====
        self.page_game = QWidget()
        v = QVBoxLayout(self.page_game)
        v.setSpacing(14)

        gallery = ImageGallery(
            images=["gm1.png", "gm1.1.png", "gm2.png", "gm2.2.png"],
            assets_dir=os.path.join(self.assets_dir, "valorant"),
            columns=2
        )

        note = QLabel("⚠ Restart after finish (first time only)")
        note.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px;")

        v.addWidget(gallery)
        v.addWidget(note)
        v.addStretch(1)

        # ===== Color Settings Tab =====
        self.page_color = QWidget()
        v = QVBoxLayout(self.page_color)

        gallery = ImageGallery(
            images=["colour1.png", "colour2.png"],
            assets_dir=os.path.join(self.assets_dir, "valorant"),
            columns=2
        )

        v.addWidget(gallery)
        v.addStretch(1)

        # ===== Low End Config Tab =====
        self.page_low = QWidget()
        v = QVBoxLayout(self.page_low)
        v.setSpacing(14)

        gallery = ImageGallery(
            images=["gf1.png", "gf2.png"],
            assets_dir=os.path.join(self.assets_dir, "valorant"),
            columns=2
        )

        btn = QPushButton("DOWNLOAD CONFIG")
        btn.setFixedHeight(42)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton{
                background:#ff7a18;
                border-radius:12px;
                font-weight:900;
            }
            QPushButton:hover{
                background:white;
            }
        """)

        btn.clicked.connect(self.install_valorant_config)

        note = QLabel("⚠ Restart after finish (first time only)")
        note.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px;")

        v.addWidget(gallery)
        v.addWidget(btn, 0, Qt.AlignCenter)
        v.addWidget(note)
        v.addStretch(1)

        # ===== True Stretch Tab =====
        self.page_stretch = QWidget()
        v = QVBoxLayout(self.page_stretch)

        stretch_imgs = [f"{i}h.png" for i in range(1, 11)]

        gallery = ImageGallery(
            images=stretch_imgs,
            assets_dir=os.path.join(self.assets_dir, "valorant"),
            columns=4
        )

        v.addWidget(gallery)
        v.addStretch(1)

        # ===== Add all pages to stack =====
        self.stack.addWidget(self.page_game)
        self.stack.addWidget(self.page_color)
        self.stack.addWidget(self.page_low)
        self.stack.addWidget(self.page_stretch)

        main.addWidget(self.stack, 1)

        # ===== SIGNALS =====
        self.btn_game.clicked.connect(lambda: self.switch_tab(0))
        self.btn_color.clicked.connect(lambda: self.switch_tab(1))
        self.btn_low.clicked.connect(lambda: self.switch_tab(2))
        self.btn_stretch.clicked.connect(lambda: self.switch_tab(3))

    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        self.btn_game.setChecked(index == 0)
        self.btn_color.setChecked(index == 1)
        self.btn_low.setChecked(index == 2)
        self.btn_stretch.setChecked(index == 3)

    def install_valorant_config(self):
        import shutil
        
        src = os.path.join(
            self.assets_dir,
            "valorant",
            "GameUserSettings.ini"
        )

        desktop_dir = os.path.join(
            os.path.expanduser("~"),
            "Desktop",
            "VALORANT_CONFIG"
        )
        os.makedirs(desktop_dir, exist_ok=True)

        dst = os.path.join(desktop_dir, "GameUserSettings.ini")

        try:
            shutil.copy2(src, dst)
            VAL_MSG(
                self,
                "VALORANT",
                "Config copied to Desktop ✅\n\n"
                "Folder: VALORANT_CONFIG\n\n"
                "⚠ Restart after finish (first time only)",
                "ok"
            )
        except Exception:
            VAL_MSG(
                self,
                "ERROR",
                "Failed to copy config file",
                "error"
            )


# ======================= VALORANT PAGE =======================
class ValorantPage(QWidget):
    def __init__(self):
        super().__init__()

        lay = QVBoxLayout(self)
        lay.setContentsMargins(30, 24, 30, 24)
        lay.setSpacing(18)

        # ===== HEADER =====
        header = QLabel("VALORANT")
        header.setStyleSheet("""
            color:white;
            font-size:28px;
            font-weight:900;
        """)
        lay.addWidget(header)

        # ===== TABS =====
        tabs = QHBoxLayout()
        tabs.setSpacing(16)

        self.btn_game = QPushButton("Game Settings")
        self.btn_color = QPushButton("Color Settings")
        self.btn_low = QPushButton("Low End Config")

        for b in (self.btn_game, self.btn_color, self.btn_low):
            b.setCursor(Qt.PointingHandCursor)
            b.setCheckable(True)
            b.setStyleSheet("""
                QPushButton {
                    background:transparent;
                    color:rgba(255,255,255,0.55);
                    font-size:13px;
                    font-weight:800;
                    padding:6px 10px;
                    border:none;
                }
                QPushButton:checked {
                    color:white;
                }
            """)

        self.btn_game.setChecked(True)

        tabs.addWidget(self.btn_game)
        tabs.addWidget(self.btn_color)
        tabs.addWidget(self.btn_low)
        tabs.addStretch(1)

        lay.addLayout(tabs)

        # ===== CONTENT =====
        self.stack = QStackedWidget()

        self.page_game = QLabel("Game Settings Content")
        self.page_color = QLabel("Color Settings Content")
        self.page_low = QLabel("Low End Config Content")

        for p in (self.page_game, self.page_color, self.page_low):
            p.setAlignment(Qt.AlignCenter)
            p.setStyleSheet("color:rgba(255,255,255,0.45); font-size:13px;")

        self.stack.addWidget(self.page_game)
        self.stack.addWidget(self.page_color)
        self.stack.addWidget(self.page_low)

        lay.addWidget(self.stack, 1)

        # ===== SIGNALS =====
        self.btn_game.clicked.connect(lambda: self.switch_tab(0))
        self.btn_color.clicked.connect(lambda: self.switch_tab(1))
        self.btn_low.clicked.connect(lambda: self.switch_tab(2))

    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)

        self.btn_game.setChecked(index == 0)
        self.btn_color.setChecked(index == 1)
        self.btn_low.setChecked(index == 2)


# ======================= WHERE WINDS MEET DIALOG =======================
class WhereWindsMeetDialog(QDialog):
    def __init__(self, parent=None, assets_dir=None, scripts_dir=None):
        super().__init__(parent)

        self.assets_dir = assets_dir
        self.scripts_dir = scripts_dir

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        self.resize(820, 460)

        root = QFrame(self)
        root.setStyleSheet("""
            QFrame{
                border-radius:18px;
                background:rgba(0,0,0,0.88);
                border:1px solid rgba(255,255,255,0.14);
            }
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(root)

        inside = QVBoxLayout(root)
        inside.setContentsMargins(18, 16, 18, 16)
        inside.setSpacing(10)

        # ===== Top bar =====
        top = QHBoxLayout()
        top.setSpacing(10)

        title = QLabel("WHERE WINDS MEET")
        title.setStyleSheet("color:white; font-size:18px; font-weight:900;")
        top.addWidget(title)

        top.addStretch(1)

        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(34, 28)
        close_btn.setStyleSheet("""
            QPushButton{
                border:none;
                background:transparent;
                color:rgba(255,255,255,0.75);
                font-size:14px;
                font-weight:900;
            }
            QPushButton:hover{ color:white; }
        """)
        close_btn.clicked.connect(self.close)
        top.addWidget(close_btn)

        inside.addLayout(top)

        desc = QLabel("Select an option ✅")
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:12px; font-weight:650;")
        inside.addWidget(desc)

        inside.addSpacing(8)

        # ================= Buttons Row =================
        row = QHBoxLayout()
        row.setSpacing(10)

        self.btn_setting = QPushButton("Game Setting")
        self.btn_files   = QPushButton("Game Files")
        self.btn_lowend  = QPushButton("Low End Config (Optional Test)")

        for b in [self.btn_setting, self.btn_files, self.btn_lowend]:
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(44)

        row.addWidget(self.btn_setting)
        row.addWidget(self.btn_files)
        row.addWidget(self.btn_lowend)
        inside.addLayout(row)

        # ✅ Styles
        self.style_normal = """
            QPushButton{
                border-radius:14px;
                background:rgba(255,255,255,0.06);
                border:1px solid rgba(255,255,255,0.12);
                color:white;
                font-size:12px;
                font-weight:800;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """

        self.style_active = """
            QPushButton{
                border-radius:14px;
                background:rgba(0,255,0,0.18);
                border:1px solid rgba(0,255,0,0.55);
                color:white;
                font-size:12px;
                font-weight:900;
            }
            QPushButton:hover{
                background:rgba(0,255,0,0.25);
                border:1px solid rgba(0,255,0,0.75);
            }
        """

        self.btn_setting.setStyleSheet(self.style_normal)
        self.btn_files.setStyleSheet(self.style_normal)
        self.btn_lowend.setStyleSheet(self.style_normal)

        inside.addSpacing(10)

        # ================= Content Box =================
        self.box = QFrame()
        self.box.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        b = QVBoxLayout(self.box)
        b.setContentsMargins(14, 12, 14, 12)
        b.setSpacing(10)

        self.box_title = QLabel("Choose an option ✅")
        self.box_title.setStyleSheet("color:white; font-size:13px; font-weight:900;")
        b.addWidget(self.box_title)

        self.box_desc = QLabel("Click one of the options above.")
        self.box_desc.setWordWrap(True)
        self.box_desc.setStyleSheet("color:rgba(255,255,255,0.60); font-size:11px; font-weight:650;")
        b.addWidget(self.box_desc)

        # ✅ Images Row
        self.images_row = QHBoxLayout()
        self.images_row.setSpacing(10)
        b.addLayout(self.images_row)

        # ✅ Red note
        self.red_note = QLabel("")
        self.red_note.setWordWrap(True)
        self.red_note.setStyleSheet("color:rgb(255,60,60); font-size:11px; font-weight:900;")
        b.addWidget(self.red_note)

        # ✅ Action button
        self.action_btn = QPushButton("RUN")
        self.action_btn.setCursor(Qt.PointingHandCursor)
        self.action_btn.setFixedHeight(44)
        self.action_btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.35);
                border:1px solid rgba(255,255,255,0.12);
                color:rgb(220,0,0);
                font-size:14px;
                font-weight:900;
                letter-spacing:1px;
            }
            QPushButton:hover{
                background:rgba(120,0,0,0.55);
                border:1px solid rgba(255,255,255,0.18);
                color:rgb(255,50,50);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """)
        b.addWidget(self.action_btn)

        inside.addWidget(self.box, 1)

        # ================= Events =================
        self.btn_setting.clicked.connect(lambda: self.select_option("setting"))
        self.btn_files.clicked.connect(lambda: self.select_option("files"))
        self.btn_lowend.clicked.connect(lambda: self.select_option("lowend"))
        self.action_btn.clicked.connect(self.run_selected)

        self.current_option = None
        self.select_option("setting")

    def clear_images(self):
        while self.images_row.count():
            item = self.images_row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def make_img_btn(self, img_name: str, w=170, h=95):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedSize(w, h)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.10);
            }
            QPushButton:hover{
                border:1px solid rgba(255,255,255,0.22);
                background:rgba(255,255,255,0.05);
            }
        """)

        path = os.path.join(self.assets_dir, img_name) if self.assets_dir else ""

        if os.path.exists(path):
            btn.setIcon(QIcon(path))
            btn.setIconSize(QSize(w, h))
            btn.clicked.connect(lambda: ImagePreview(path, self).exec())
        else:
            btn.setText(f"Not Found ❌\n{img_name}")
            btn.setStyleSheet("color:white; font-weight:900;")

        return btn

    def set_active(self, active_btn):
        for b in [self.btn_setting, self.btn_files, self.btn_lowend]:
            b.setStyleSheet(self.style_normal)
        active_btn.setStyleSheet(self.style_active)

    def select_option(self, option: str):
        self.current_option = option
        self.clear_images()
        self.red_note.setText("")

        if option == "setting":
            self.set_active(self.btn_setting)
            self.box_title.setText("Game Setting ✅")
            self.box_desc.setText("Best in-game settings to get better performance and stable FPS.")
            self.action_btn.setText("SHOW SETTINGS")

            # ✅ 4 صور
            imgs = ["wwm (1).png", "wwm (2).png", "wwm (3).png", "wwm (4).png"]
            for img in imgs:
                self.images_row.addWidget(self.make_img_btn(img, 170, 95))

            # ✅ نوت تحت اخر صورة
            self.red_note.setText("Try one time OFF one time ON depend on your GPU ✅")

        elif option == "files":
            self.set_active(self.btn_files)
            self.box_title.setText("Game Files ✅")
            self.box_desc.setText("Important images / files for the game.")
            self.action_btn.setText("SHOW IMP")

            # ✅ صورتين IMP
            imgs = ["imp (1).png", "imp (2).png"]
            for img in imgs:
                self.images_row.addWidget(self.make_img_btn(img, 260, 140))

        else:
            self.set_active(self.btn_lowend)
            self.box_title.setText("Low End Config ✅")
            self.box_desc.setText("Optional test config for weak PCs.")
            self.action_btn.setText("APPLY LOW END AND DOWNLOAD")

            # ✅ نوت بالاحمر
            self.red_note.setText("Save backup gaem setting ✅")

    def run_selected(self):
        # (1) Setting / Files: مجرد عرض
        if self.current_option in ["setting", "files"]:
            VAL_MSG(self, "VALHALLA", "✅ Done.", "info")
            return

        # (2) Low End: Download zip
        zip_name = "low end setting.zip"
        zip_path = os.path.join(self.assets_dir, zip_name)

        if not os.path.exists(zip_path):
            VAL_MSG(self, "VALHALLA", f"Not Found ❌\n{zip_name}", "warning")
            return

        desktop = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")
        os.makedirs(desktop, exist_ok=True)

        try:
            import shutil
            dst = os.path.join(desktop, zip_name)
            shutil.copy2(zip_path, dst)
            VAL_MSG(self, "VALHALLA", f"✅ Downloaded to Desktop:\n{zip_name}", "info")
        except Exception as e:
            VAL_MSG(self, "VALHALLA", f"Failed ❌\n{e}", "error")


# ======================= AMD GUIDE DIALOG =======================
class AmdGuideDialog(QDialog):
    def __init__(self, parent=None, assets_dir=None):
        super().__init__(parent)

        self.assets_dir = assets_dir

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        self.resize(720, 420)

        root = QFrame(self)
        root.setStyleSheet("""
            QFrame{
                border-radius:18px;
                background:rgba(0,0,0,0.88);
                border:1px solid rgba(255,255,255,0.14);
            }
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(root)

        inside = QVBoxLayout(root)
        inside.setContentsMargins(18, 16, 18, 16)
        inside.setSpacing(10)

        # ===== Title row =====
        top = QHBoxLayout()
        top.setSpacing(10)

        title = QLabel("AMD Monitor Options")
        title.setStyleSheet("color:white; font-size:18px; font-weight:900;")
        top.addWidget(title)

        top.addStretch(1)

        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(34, 28)
        close_btn.setStyleSheet("""
            QPushButton{
                border:none;
                background:transparent;
                color:rgba(255,255,255,0.75);
                font-size:14px;
                font-weight:900;
            }
            QPushButton:hover{ color:white; }
        """)
        close_btn.clicked.connect(self.close)
        top.addWidget(close_btn)

        inside.addLayout(top)

        desc = QLabel("Download CRU and follow the guide ✅")
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:12px; font-weight:650;")
        inside.addWidget(desc)

        inside.addSpacing(8)

        # ================= Buttons Row =================
        profiles_row = QHBoxLayout()
        profiles_row.setSpacing(10)

        self.btn_install_cru = QPushButton("Install CRU")
        self.btn_guide = QPushButton("Open Guide")

        for b in [self.btn_install_cru, self.btn_guide]:
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(44)

        inside.addLayout(profiles_row)
        profiles_row.addWidget(self.btn_install_cru)
        profiles_row.addWidget(self.btn_guide)

        # ✅ Styles
        self.style_normal = """
            QPushButton{
                border-radius:14px;
                background:rgba(255,255,255,0.06);
                border:1px solid rgba(255,255,255,0.12);
                color:white;
                font-size:12px;
                font-weight:800;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """

        self.style_active = """
            QPushButton{
                border-radius:14px;
                background:rgba(0,255,0,0.18);
                border:1px solid rgba(0,255,0,0.55);
                color:white;
                font-size:12px;
                font-weight:900;
            }
            QPushButton:hover{
                background:rgba(0,255,0,0.25);
                border:1px solid rgba(0,255,0,0.75);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """

        # Default styles
        self.btn_install_cru.setStyleSheet(self.style_normal)
        self.btn_guide.setStyleSheet(self.style_normal)

        inside.addSpacing(8)

        # ================= Profile View Box =================
        self.profile_box = QFrame()
        self.profile_box.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        pb = QVBoxLayout(self.profile_box)
        pb.setContentsMargins(14, 12, 14, 12)
        pb.setSpacing(10)

        self.profile_title = QLabel("AMD Monitor Setup")
        self.profile_title.setStyleSheet("color:white; font-size:13px; font-weight:900;")
        pb.addWidget(self.profile_title)

        self.profile_desc = QLabel("Click Install CRU to download Custom Resolution Utility, or Open Guide for instructions.")
        self.profile_desc.setStyleSheet("color:rgba(255,255,255,0.60); font-size:11px; font-weight:650;")
        self.profile_desc.setWordWrap(True)
        pb.addWidget(self.profile_desc)

        # ✅ Images Row
        self.images_row = QHBoxLayout()
        self.images_row.setSpacing(10)
        pb.addLayout(self.images_row)

        pb.addStretch(1)
        inside.addWidget(self.profile_box, 1)

        # ================= Events =================
        self.btn_install_cru.clicked.connect(self.install_cru)
        self.btn_guide.clicked.connect(self.open_guide)

    def install_cru(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        cru_zip = os.path.join(self.assets_dir, "CRU.zip")
        extract_dir = os.path.join(desktop, "CRU")

        if not os.path.exists(cru_zip):
            VAL_MSG(self, "VALHALLA", "CRU.zip not found in assets ❌", "error")
            return

        try:
            if not os.path.exists(extract_dir):
                os.makedirs(extract_dir)

            with zipfile.ZipFile(cru_zip, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)

            exe = os.path.join(extract_dir, "CRU.exe")
            if os.path.exists(exe):
                process = subprocess.Popen(
                    exe,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.PIPE,
                    text=True
                )
                out, _ = process.communicate()
                
                if process.returncode == 0:
                    print(f"✅ [VALHALLA] OK → CRU (AMD) executed successfully")
                else:
                    print(f"⚠ [VALHALLA] CRU (AMD) launched but may have exited with code {process.returncode}")

            VAL_MSG(
                self,
                "VALHALLA",
                "CRU extracted & launched from Desktop ✅",
                "success"
            )
        except Exception as e:
            VAL_MSG(self, "VALHALLA", f"CRU failed ❌\n{e}", "error")

    def open_guide(self):
        # Show AMD setup guide
        guide_path = os.path.join(self.assets_dir, "amd_guide.png")
        if os.path.exists(guide_path):
            ImagePreview(guide_path, self).exec()
        else:
            VAL_MSG(self, "VALHALLA", "AMD guide not found ❌", "warning")


# ======================= MONITOR PAGE =======================
class MonitorPage(QWidget):
    def __init__(self, scripts_dir: str, assets_dir: str):
        super().__init__()
        self.scripts_dir = scripts_dir
        self.assets_dir = assets_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        # ✅ Header Row (Title + Settings Button)
        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        title = QLabel("Monitor")
        title.setStyleSheet("color:white; font-size:28px; font-weight:900;")
        header_row.addWidget(title)

        header_row.addSpacing(12)
        header_row.addStretch(1)

        # ✅ زرار الاعدادات
        self.monitor_menu_btn = QPushButton()
        self.monitor_menu_btn.setCursor(Qt.PointingHandCursor)
        self.monitor_menu_btn.setFixedSize(44, 44)

        icon_path = os.path.join(self.assets_dir, "coreoff.png")
        if os.path.exists(icon_path):
            self.monitor_menu_btn.setIcon(QIcon(icon_path))
            self.monitor_menu_btn.setIconSize(QSize(34, 34))
        else:
            self.monitor_menu_btn.setText("⚙")

        self.monitor_menu_btn.setStyleSheet("""
            QPushButton{
                border:none;
                border-radius:14px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.12);
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.45);
            }
        """)

        header_row.addWidget(self.monitor_menu_btn)

        lay.addLayout(header_row)

        # ✅ Description
        desc = QLabel("Enhance your monitor models - stretch - true stretch - increase HZ of the screen etc.......")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        # ✅ Cards Row
        cards_row = QHBoxLayout()
        cards_row.setSpacing(14)

        card_nvidia = self.make_gpu_card("nvidia", "NVIDIA", "NVIDIA monitor stretch + Hz options\n(Stretch / Hz / Custom resolution)")
        card_amd    = self.make_gpu_card("AMD", "AMD", "Increase Hz using CRU\n+ follow the guide")
        card_intel  = self.make_gpu_card("intel", "INTEL", "Intel monitor options", soon=True)

        cards_row.addWidget(card_nvidia)
        cards_row.addWidget(card_amd)
        cards_row.addWidget(card_intel)

        lay.addLayout(cards_row)
        lay.addSpacing(18)

        # ✅ Create Panels (Hidden by default)
        self.nvidia_panel = self.build_nvidia_panel()
        self.amd_panel = self.build_amd_panel()
        self.intel_panel = self.build_intel_panel()

        self.nvidia_panel.setVisible(False)
        self.amd_panel.setVisible(False)
        self.intel_panel.setVisible(False)

        lay.addWidget(self.nvidia_panel)
        lay.addWidget(self.amd_panel)
        lay.addWidget(self.intel_panel)

        lay.addStretch(1)

        # ✅ Event connections
        self.monitor_menu_btn.clicked.connect(self.open_monitor_menu)
        
        # ✅ Card click handlers
        card_nvidia.clicked.connect(self.show_nvidia)
        card_amd.clicked.connect(self.show_amd)
        card_intel.clicked.connect(self.show_intel)

    def hide_all_monitor_panels(self):
        """Hide all monitor panels - GOLDEN RULE"""
        self.nvidia_panel.setVisible(False)
        self.amd_panel.setVisible(False)
        self.intel_panel.setVisible(False)

    def show_nvidia(self):
        """Show NVIDIA panel and hide others"""
        self.hide_all_monitor_panels()
        self.nvidia_panel.setVisible(True)

    def show_amd(self):
        """Show AMD panel and hide others"""
        self.hide_all_monitor_panels()
        self.amd_panel.setVisible(True)

    def show_intel(self):
        """Show Intel panel and hide others"""
        self.hide_all_monitor_panels()
        self.intel_panel.setVisible(True)

    def make_gpu_card(self, small_title, big_title, desc_text, soon=False):
        card = ClickableCard()
        card.setCursor(Qt.PointingHandCursor)
        card.setFixedSize(210, 125)
        card.setStyleSheet("""
            QFrame{
                border-radius:18px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
            QFrame:hover{
                background:rgba(255,255,255,0.06);
                border:1px solid rgba(255,255,255,0.18);
            }
        """)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(2)

        t1 = QLabel(small_title)
        t1.setStyleSheet("color:white; font-size:13px; font-weight:900;")
        t1.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        t2 = QLabel(big_title)
        t2.setStyleSheet("color:red; font-size:20px; font-weight:900;")
        t2.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        desc = QLabel(desc_text)
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:9px; font-weight:600;")
        desc.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        lay.addWidget(t1)
        lay.addWidget(t2)
        lay.addWidget(desc)

        if soon:
            soon_lbl = QLabel("COMING SOON ✅")
            soon_lbl.setStyleSheet("color:rgba(0,255,0,0.85); font-size:10px; font-weight:900;")
            soon_lbl.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            lay.addWidget(soon_lbl)

        lay.addStretch(1)
        return card

    def build_nvidia_panel(self):
        """Build NVIDIA Monitor Options Panel"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title = QLabel("NVIDIA Monitor Options ✅")
        title.setStyleSheet("color:white; font-size:16px; font-weight:900;")
        layout.addWidget(title)

        self.follow_lbl = QLabel("✅ Follow the guide step by step")
        self.follow_lbl.setStyleSheet("color:rgba(255,255,255,0.75); font-size:12px; font-weight:650;")
        layout.addWidget(self.follow_lbl)

        btn = QPushButton("Open Guide")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(44)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.12);
                color:white;
                font-size:12px;
                font-weight:800;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """)
        btn.clicked.connect(self.open_nvidia_dialog)
        layout.addWidget(btn)

        layout.addStretch(1)
        return frame

    def build_amd_panel(self):
        """Build AMD Monitor Options Panel"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title = QLabel("AMD Monitor Options ✅")
        title.setStyleSheet("color:white; font-size:16px; font-weight:900;")
        layout.addWidget(title)

        self.amd_follow = QLabel("✅ Download CRU and follow the guide")
        self.amd_follow.setStyleSheet("color:rgba(255,255,255,0.75); font-size:12px; font-weight:650;")
        layout.addWidget(self.amd_follow)

        btn = QPushButton("Install CRU")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(44)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.12);
                color:white;
                font-size:12px;
                font-weight:800;
            }
            QPushButton:hover{
                background:rgba(255,255,255,0.10);
                border:1px solid rgba(255,255,255,0.20);
            }
            QPushButton:pressed{
                background:rgba(0,0,0,0.55);
            }
        """)
        btn.clicked.connect(self.install_cru)
        layout.addWidget(btn)

        layout.addStretch(1)
        return frame

    def build_intel_panel(self):
        """Build Intel Monitor Options Panel"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame{
                border-radius:16px;
                background:rgba(0,0,0,0.30);
                border:1px solid rgba(255,255,255,0.10);
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title = QLabel("Intel Monitor Options ✅")
        title.setStyleSheet("color:white; font-size:16px; font-weight:900;")
        layout.addWidget(title)

        self.intel_follow = QLabel("✅ Coming soon")
        self.intel_follow.setStyleSheet("color:rgba(255,255,255,0.75); font-size:12px; font-weight:650;")
        layout.addWidget(self.intel_follow)

        btn = QPushButton("Coming Soon")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(44)
        btn.setEnabled(False)
        btn.setStyleSheet("""
            QPushButton{
                border-radius:14px;
                background:rgba(0,0,0,0.15);
                border:1px solid rgba(255,255,255,0.06);
                color:rgba(255,255,255,0.35);
                font-size:12px;
                font-weight:800;
            }
        """)
        layout.addWidget(btn)

        layout.addStretch(1)
        return frame

    def open_monitor_menu(self):
        img_path = os.path.join(self.assets_dir, "coreoff.png")
        if os.path.exists(img_path):
            ImagePreview(img_path, self).exec()
        else:
            VAL_MSG(self, "VALHALLA", "coreoff.png not found ❌", "warning")

    def open_nvidia_dialog(self):
        dlg = NvidiaGuideDialog(self, assets_dir=self.assets_dir)
        dlg.exec()

    def install_cru(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        cru_zip = os.path.join(self.assets_dir, "CRU.zip")
        extract_dir = os.path.join(desktop, "CRU")

        if not os.path.exists(cru_zip):
            VAL_MSG(self, "VALHALLA", "CRU.zip not found in assets ❌", "error")
            return

        try:
            if not os.path.exists(extract_dir):
                os.makedirs(extract_dir)

            with zipfile.ZipFile(cru_zip, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)

            exe = os.path.join(extract_dir, "CRU.exe")
            if os.path.exists(exe):
                process = subprocess.Popen(
                    exe,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.PIPE,
                    text=True
                )
                out, _ = process.communicate()
                
                if process.returncode == 0:
                    print(f"✅ [VALHALLA] OK → CRU executed successfully")
                else:
                    print(f"⚠ [VALHALLA] CRU launched but may have exited with code {process.returncode}")

            VAL_MSG(
                self,
                "VALHALLA",
                "CRU extracted & launched from Desktop ✅",
                "success"
            )
        except Exception as e:
            VAL_MSG(self, "VALHALLA", f"CRU failed ❌\n{e}", "error")


# ======================= IMAGE PREVIEW =======================
class ImagePreview(QDialog):
    def __init__(self, img_path: str, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

        box = QFrame(self)
        box.setStyleSheet("""
            QFrame{
                border-radius:18px;
                background:rgba(0,0,0,0.88);
                border:1px solid rgba(255,255,255,0.14);
            }
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0,0,0,0)
        lay.addWidget(box)

        inside = QVBoxLayout(box)
        inside.setContentsMargins(14, 14, 14, 14)
        inside.setSpacing(10)

        lbl = QLabel()
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color:white;")

        pix = QPixmap(img_path)
        if not pix.isNull():
            lbl.setPixmap(pix.scaled(820, 520, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        inside.addWidget(lbl)

        self.resize(860, 560)
    def mousePressEvent(self, e):
        self.close()


# ✅ Helper function
def is_installed(desktop_path, filename):
    return os.path.exists(os.path.join(desktop_path, filename))


# ======================= SETUP PAGE =======================
class SetupPage(QWidget):
    def __init__(self):
        super().__init__()

        print("🔥 SETUP PAGE LOADED FROM:", __file__)

        self.desktop = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(12)

        title = QLabel("Setup")
        title.setStyleSheet("color:white; font-size:28px; font-weight:900;")
        lay.addWidget(title)

        desc = QLabel("This tab contains tools that will help you boost and optimize your PC.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:rgba(255,255,255,0.70); font-size:11px;")
        lay.addWidget(desc)

        lay.addSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea{ border:none; background:transparent; }
            QScrollBar:vertical{
                background:rgba(0,0,0,0.15);
                width:8px;
                border-radius:4px;
            }
            QScrollBar::handle:vertical{
                background:rgba(255,255,255,0.25);
                border-radius:4px;
                min-height:30px;
            }
            QScrollBar::handle:vertical:hover{
                background:rgba(255,255,255,0.40);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical{ height:0px; }
        """)
        lay.addWidget(scroll, 1)

        container = QWidget()
        self.v = QVBoxLayout(container)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)
        scroll.setWidget(container)

        # ✅ tools - Explicit format (name, key, note)
        self.tools = [
            ("Visual C++ Runtimes", "vcredist_x64", ""),
            ("DirectX Web Setup", "dx", "Better to play on DX11"),
            ("Bloatbox", "bloatbox", ""),
            ("DDU", "ddu", ""),
            ("Geek Uninstaller", "geek", ""),
            ("HDD Sentinel", "hdsentinel", ""),
            ("MSI Afterburner", "msi_afterburner", ""),
            ("NVIDIA App", "nvidia", ""),
            ("Wise Memory Optimizer", "wmo", ""),
            ("Defender Control (DControl)", "dcontrol", "Ticket required"),
            ("Windows Update Blocker (WUB)", "wub", "Ticket required"),
        ]

        self.cards = []
        for t in self.tools:
            card = self.make_card(*t)
            self.v.addWidget(card)

        self.v.addStretch(1)

        self.refresh_installed()

    def refresh_installed(self):
        for info in self.cards:
            filename = info["filename"]
            status = info["status"]

            if is_installed(self.desktop, filename):
                status.setText("● DOWNLOADED")
                status.setStyleSheet("color:orange; font-size:11px; font-weight:900;")
            else:
                status.setText("● NOT DOWNLOADED")
                status.setStyleSheet("color:rgba(255,255,255,0.50); font-size:11px; font-weight:900;")

    def make_card(self, name, key, note=""):
        # Use the key to lookup tool metadata from TOOLS_DOWNLOADS
        tool = TOOLS_DOWNLOADS.get(key, {})
        filename = tool.get("file", "")
        url = tool.get("url", "")
        installer_type = tool.get("type", "direct")

        card = QFrame()
        card.setStyleSheet("""
            QFrame{
                border-radius:14px;
                background:rgba(0,0,0,0.22);
                border:1px solid rgba(255,255,255,0.08);
            }
        """)

        h = QHBoxLayout(card)
        h.setContentsMargins(14, 12, 14, 12)
        h.setSpacing(12)

        # LEFT
        left = QVBoxLayout()
        left.setSpacing(2)

        tname = QLabel(name)
        tname.setStyleSheet("color:white; font-size:15px; font-weight:900;")
        left.addWidget(tname)

        meta = QLabel(filename)
        meta.setStyleSheet("color:rgba(255,255,255,0.55); font-size:10px;")
        left.addWidget(meta)

        if note:
            n = QLabel(f"⚠ {note}")
            n.setStyleSheet("color:rgba(255,200,0,0.90); font-size:10px; font-weight:800;")
            left.addWidget(n)

        # Progress
        pb = QProgressBar()
        pb.setRange(0, 100)
        pb.setValue(0)
        pb.setTextVisible(False)
        pb.setFixedHeight(8)
        pb.setStyleSheet("""
            QProgressBar{
                border:none;
                border-radius:4px;
                background:rgba(255,255,255,0.12);
            }
            QProgressBar::chunk{
                border-radius:4px;
                background:rgba(255,255,255,0.60);
            }
        """)
        pb.setVisible(False)
        left.addWidget(pb)

        h.addLayout(left, 1)

        # RIGHT
        right = QVBoxLayout()
        right.setSpacing(6)

        status = QLabel("● NOT DOWNLOADED")
        status.setStyleSheet("color:rgba(255,255,255,0.50); font-size:11px; font-weight:900;")
        status.setAlignment(Qt.AlignRight)
        right.addWidget(status)

        btn = action_btn("Install")
        btn.setFixedWidth(120)
        right.addWidget(btn, 0, Qt.AlignRight)

        h.addLayout(right)

        # store card info
        info = {
            "key": key,
            "name": name,
            "filename": filename,
            "url": url,
            "note": note,
            "installer_type": installer_type,
            "status": status,
            "btn": btn,
            "pb": pb,
            "worker": None
        }
        
        # If URL is actually a file_id (used for Google Drive), store it separately
        if installer_type == "download-gdrive":
            info["file_id"] = url
            info.pop("url", None)
        
        self.cards.append(info)
        # register card in global map for quick lookup by handle_install
        try:
            TOOL_CARD_MAP[key] = info
        except Exception:
            pass

        btn.clicked.connect(lambda _, k=key: handle_install(k))
        return card


# ======================= HOME PAGE (NEW) =======================
class HomePage(QWidget):
    def __init__(self, assets_dir: str):
        super().__init__()
        self.assets_dir = assets_dir

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(10)

        # ✅ Big title
        welcome_row = QHBoxLayout()
        welcome_row.setSpacing(10)

        # ✅ Black Heart icon (welcome.png)
        heart = QLabel()
        heart.setFixedSize(46, 46)
        heart.setAlignment(Qt.AlignCenter)

        heart_path = os.path.join(self.assets_dir, "welcome.png")
        if os.path.exists(heart_path):
            heart.setPixmap(QIcon(heart_path).pixmap(46, 46))
        else:
            heart.setText("❤")
            heart.setStyleSheet("color:black; font-size:26px;")

        welcome_row.addWidget(heart)

        welcome = QLabel("Welcome To Valhalla")
        welcome.setStyleSheet("color:white; font-size:38px; font-weight:950;")
        welcome_row.addWidget(welcome)

        welcome_row.addStretch(1)
        lay.addLayout(welcome_row)

        # ✅ Subtitle
        subtitle = QLabel(
            "We're excited to help you improve your gaming experience with our tweaks.\n"
            "Enjoy a smoother, faster, and more responsive PC!"
        )
        subtitle.setStyleSheet("color:rgba(255,255,255,0.70); font-size:12px; font-weight:650;")
        subtitle.setWordWrap(True)
        lay.addWidget(subtitle)

        lay.addSpacing(14)

        # ✅ Before we start row (flag icon)
        before_row = QHBoxLayout()
        before_row.setSpacing(10)

        flag = QLabel()
        flag.setFixedSize(34, 34)
        flag.setAlignment(Qt.AlignCenter)

        flag_path = os.path.join(self.assets_dir, "icons8-finish-flag-100.png")
        if os.path.exists(flag_path):
            flag.setPixmap(QIcon(flag_path).pixmap(34, 34))
        else:
            flag.setText("🏁")

        before_row.addWidget(flag)

        before = QLabel("Before we start")
        before.setStyleSheet("color:white; font-size:22px; font-weight:900;")
        before_row.addWidget(before)

        before_row.addStretch(1)
        lay.addLayout(before_row)

        # ✅ Before we start title موجود عندك زي ما هو

        # =========================
        # ✅ Invisible Scroll Text (NO FRAME)
        # =========================
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)  # ✅ مهم جدًا
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        # ✅ Hide scrollbar completely (بس Wheel شغال)
        scroll.setStyleSheet("""
            QScrollArea{
                border:none;
                background:transparent;
            }
            QScrollBar:vertical{
                width:0px;
                background:transparent;
            }
            QScrollBar::handle:vertical{
                background:transparent;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical{
                height:0px;
            }
        """)

        content = QWidget()
        content.setStyleSheet("background:transparent;")
        content_lay = QVBoxLayout(content)
        content_lay.setContentsMargins(0, 0, 0, 0)
        content_lay.setSpacing(0)

        points_lbl = QLabel()
        points_lbl.setWordWrap(True)
        points_lbl.setTextFormat(Qt.RichText)
        points_lbl.setStyleSheet("""
            QLabel{
                background:transparent;
                border:none;
                color:rgba(255,255,255,0.85);
                font-size:12px;
                font-weight:650;
            }
        """)

        points_lbl.setText("""
1) <b>Backup:</b> Create a restore point before making any changes.<br>
2) <b>Follow the steps:</b> Apply tweaks one by one.<br>
3) <b>Support:</b> If you need any help, feel free to ask — we're here for you 24/7.<br>
4) <b>Updates:</b> Stay tuned on our server for the latest updates.<br>
5) <b>Features:</b> We keep adding new features to help you more and more.<br>
6) <b>Enjoy:</b> Enjoy your smoother PC!<br>
""")

        content_lay.addWidget(points_lbl)
        content_lay.addStretch(1)

        scroll.setWidget(content)

        # ✅ خلي الارتفاع زي الصورة بتاعتك
        scroll.setFixedHeight(120)

        # ✅ حط السكرول تحت "Before we start"
        lay.addWidget(scroll)

        lay.addStretch(1)

        # ✅ Bottom icons (fixed like old style)
        icons_row = QHBoxLayout()
        icons_row.setSpacing(18)
        icons_row.addStretch(1)

        def bottom_icon(img_name: str, url: str = ""):
            btn = QPushButton()
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(64, 44)
            btn.setStyleSheet("""
                QPushButton{
                    border-radius:16px;
                    background:rgba(0,0,0,0.20);
                    border:1px solid rgba(255,255,255,0.10);
                }
                QPushButton:hover{
                    border:1px solid rgba(255,255,255,0.22);
                    background:rgba(255,255,255,0.05);
                }
            """)

            path = os.path.join(self.assets_dir, img_name)
            if os.path.exists(path):
                btn.setIcon(QIcon(path))
                btn.setIconSize(QSize(30, 30))

            if url:
                btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))

            return btn

        # ✅ Discord / YouTube / Website
        icons_row.addWidget(bottom_icon("icons8-discord-50.png", "https://discord.gg/yjN2XE2uT4"))
        icons_row.addWidget(bottom_icon("icons8-youtube-50.png", "https://www.youtube.com/@wegamers5034"))
        icons_row.addWidget(bottom_icon("icons8-internet-50.png", ""))  # الموقع فاضي حاليا

        icons_row.addStretch(1)
        lay.addLayout(icons_row)


# ======================= HELP CENTER PAGE (FREE TEXT) =======================
class HelpCenterPage(QWidget):
    def __init__(self):
        super().__init__()

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 20, 28, 20)
        lay.setSpacing(8)

        # ✅ Title فوق عادي
        title = QLabel("Help Center")
        title.setStyleSheet("color:white; font-size:28px; font-weight:950;")
        lay.addWidget(title)

        subtitle = QLabel("Support • Tickets • Discord • Developer ✅")
        subtitle.setStyleSheet("color:rgba(255,255,255,0.65); font-size:11px; font-weight:650;")
        lay.addWidget(subtitle)

        lay.addSpacing(6)

        discord_link = "https://discord.gg/yjN2XE2uT4"

        # ✅ الكلام حر بدون فريم
        text = f"""
<span style="color:rgba(255,255,255,0.85); font-size:13px; font-weight:700;">
Need help? We got you ✅
</span>
<br><br>

✅ <b>24/7 Support</b><br>
I'm available <b>24 hours</b> to help you with <b>anything</b> — any time, any issue.<br><br>

🎟 <b>Open a Ticket on our Discord</b><br>
If you face any problem, open a <b>ticket</b> in the server and we will reply <b>immediately</b> ✅<br><br>

🛠 <b>Any Issue Support Available</b><br>
Performance • FPS Drops • Ping • Stutters • Windows Tweaks • GPU/CPU Settings • Game Configs • Fix Errors ✅<br><br>

📌 <b>Discord Support Channel:</b>
<span style="color:rgb(0,200,255); font-weight:900;">DISCORD SUPPORT</span><br><br>

👑 <b>Developer:</b>
<span style="color:rgb(255,80,80); font-weight:900;">Hessensen</span><br><br>

🔗 <b>Join Our Discord Server</b><br>
<a href="{discord_link}" style="color:rgb(0,200,255); font-weight:900; text-decoration:none;">
{discord_link}
</a>
<br><br>

🔥 <b>Motivation</b><br>
You're not alone — we boost your PC step by step 💪<br>
One tweak at a time = maximum stability ✅<br>
Welcome to <b>VALHALLA</b> ⚔️
"""

        lbl = QLabel()
        lbl.setWordWrap(True)
        lbl.setTextFormat(Qt.RichText)
        lbl.setOpenExternalLinks(True)
        lbl.setText(text)

        lbl.setStyleSheet("""
            QLabel{
                background:transparent;
                border:none;
                color:rgba(255,255,255,0.88);
                font-size:12px;
                font-weight:650;
            }
        """)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        scroll.setStyleSheet("""
            QScrollArea{ border:none; background:transparent; }
            QScrollBar:vertical{ width:0px; background:transparent; }
        """)

        content = QWidget()
        v = QVBoxLayout(content)
        v.setContentsMargins(0, 0, 0, 0)
        v.addWidget(lbl)
        v.addStretch(1)

        scroll.setWidget(content)
        lay.addWidget(scroll, 1)

# ======================= MAIN WINDOW =======================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # ================= SECURITY GATE: SESSION MUST EXIST =================
        base_dir = BASE_DIR
        session_path = SESSION_PATH
        
        # ✅ CRITICAL: If no session, someone bypassed login → ALERT
        if not os.path.exists(session_path):
            print("❌ SECURITY GATE FAILED: App opened without valid session!")
            from security_guard import security_violation
            
            security_violation(
                reason="MainWindow opened without session.json - possible bypass attempt",
                detected="NO_LOGIN_SESSION",
                base_dir=base_dir,
                hwnd=int(self.winId()) if hasattr(self, 'winId') else None
            )
            hard_kill()
            return
        
        # ================= SESSION VALIDATION CHECK =================
        # ✅ Check if session.json exists and is valid
        if not os.path.exists(session_path):
            print("❌ Session validation failed: No active session")
            hard_kill()
            return
        
        try:
            with open(session_path, "r", encoding="utf-8") as f:
                session_data = json.load(f)
            
            # ✅ Verify session has required fields
            if not session_data.get("username"):
                print("❌ Session validation failed: Invalid session data")
                hard_kill()
                return
                
        except Exception as e:
            print(f"❌ Session validation failed: {e}")
            hard_kill()
            return

        # ================= INTEGRITY CHECK (ANTI-TAMPER) =================
        manifest_path = os.path.join(base_dir, "manifest.json")
        
        # ✅ Store for periodic checks
        self.session_path = session_path

        ok, reason = SECURITY.verify_manifest()
        if not ok:
            SECURITY.graceful_violation(reason)
            return

        self.setWindowTitle(APP_TITLE)
        self.setFixedSize(900, 520)

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.base_dir = PATHS.base_dir
        self.assets_dir = PATHS.assets_dir
        self.scripts_dir = PATHS.scripts_dir
        
        ENGINE.output.connect(self.on_engine_output)
        ENGINE.finished.connect(self.on_engine_finished)
        self.live_terminal = ValhallaLiveTerminal(self)
        
        self.engine_watchdog = QTimer(self)
        self.engine_watchdog.timeout.connect(self.watch_engine_state)
        self.engine_watchdog.start(5000)
        
        # ✅ Initialize script runner state
        self.pending_scripts = []
        self.last_script_click = 0
        self.success_runs = 0
        self.failed_runs = 0
        self._running_processes = []

        def A(filename: str):
            path = os.path.join(self.assets_dir, filename)
            if os.path.exists(path):
                return path
            return os.path.join(self.assets_dir, "home.png")

        root = QWidget()
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(0)
        
        self.card = QFrame()
        self.card.setObjectName("card")
        self.card.setStyleSheet("""
            QFrame#card{
                border-radius:14px;
                border:1px solid rgba(255,255,255,0.08);
                background:qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(160,0,0,0.98),
                    stop:0.40 rgba(90,0,0,0.90),
                    stop:0.70 rgba(20,0,0,0.92),
                    stop:1 rgba(0,0,0,0.98)
                );
            }
        """)
        outer.addWidget(self.card)

        main = QHBoxLayout(self.card)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("""
            QFrame{
                background:rgba(0,0,0,0.18);
                border-top-left-radius:14px;
                border-bottom-left-radius:14px;
            }
        """)
        s_lay = QVBoxLayout(sidebar)
        s_lay.setContentsMargins(16, 16, 16, 16)
        s_lay.setSpacing(6)

        top_logo = QFrame()
        top_logo.setFixedHeight(52)
        top_logo.setStyleSheet("""
            QFrame{
                background:rgba(0,0,0,0.12);
                border-radius:12px;
            }
        """)
        logo_lay = QHBoxLayout(top_logo)
        logo_lay.setContentsMargins(10, 6, 10, 6)
        logo_lay.setSpacing(10)

        logo_icon = QLabel()
        logo_icon.setFixedSize(34, 34)
        pix = QPixmap(A("val.png"))
        logo_icon.setPixmap(
            pix.scaled(
                34,
                34,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )
        logo_lay.addWidget(logo_icon)

        logo_text = QLabel("Valhalla")
        logo_text.setStyleSheet("color:rgba(255,255,255,0.90); font-size:16px; font-weight:750;")
        logo_lay.addWidget(logo_text)
        logo_lay.addStretch(1)

        s_lay.addWidget(top_logo)
        s_lay.addSpacing(8)

        self.nav_buttons = []

        self.btn_home = side_button("Home", A("home.png"))
        self.btn_net = side_button("Internet", A("internet.png"))
        self.btn_hard = side_button("Hard Optimize", A("hard_optimize.png"))
        self.btn_perf = side_button("Performance", A("performance.png"))
        self.btn_checkup = side_button("Checkup", A("checkup.png"))
        self.btn_win = side_button("Windows Optimize", A("windows_optimize.png"))
        self.btn_cleaner = side_button("Cleaner", A("cleaner.png"))
        self.btn_ram = side_button("RAM Optimize", A("ram_optimize.png"))
        self.btn_gpu = side_button("GPU Optimize", A("gpu.png"))
        self.btn_cpu = side_button("CPU Optimizer", A("cpu.png"))
        self.btn_monitor = side_button("Monitor", A("monitor_optimize.png"))
        self.btn_games = side_button("Games", A("games_icon.png"))
        self.btn_setup = side_button("Setup", A("setup.png"))
        self.btn_specs = side_button("Specs", A("Button1.png"))
        self.btn_help = side_button("Help Center", A("help.png"))
        self.btn_terminal = side_button("Terminal", A("performance.png"))

        for b in [self.btn_home, self.btn_net, self.btn_hard, self.btn_perf, self.btn_checkup, self.btn_win, self.btn_cleaner, self.btn_ram, self.btn_gpu, self.btn_cpu, self.btn_monitor, self.btn_games, self.btn_setup, self.btn_specs, self.btn_help, self.btn_terminal]:
            s_lay.addWidget(b)
            self.nav_buttons.append(b)

        s_lay.addStretch(1)
        main.addWidget(sidebar)

        # separator
        sep = QFrame()
        sep.setFixedWidth(2)
        sep.setStyleSheet("background:rgba(0,0,0,0.55);")
        main.addWidget(sep)

        # Content
        content = QFrame()
        content.setStyleSheet("background:transparent;")
        c_lay = QVBoxLayout(content)
        c_lay.setContentsMargins(18, 14, 18, 14)
        c_lay.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(10)

        title = QLabel(APP_TITLE)
        title.setStyleSheet("color:white; font-size:26px; font-weight:450;")
        top.addWidget(title)

        top.addStretch(1)
        self.min_btn = top_win_btn("—")
        self.close_btn = top_win_btn("✕")
        top.addWidget(self.min_btn)
        top.addWidget(self.close_btn)

        c_lay.addLayout(top)

        tagline = QLabel(APP_TAGLINE)
        tagline.setStyleSheet("color:rgba(255,255,255,0.55); font-size:11px; font-style:italic;")
        c_lay.addWidget(tagline)

        self.pages = QStackedWidget()
        self.pages.setStyleSheet("background:transparent; border:none;")
        self.pages.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Store index for games_stack (will be set after adding it)
        self.games_stack_index = None

        # Pages
        self.home_page = HomePage(self.assets_dir)
        self.pages.addWidget(self.home_page)

        self.internet_page = InternetPage(self.scripts_dir)
        self.internet_page.run_requested.connect(self.run_script_from_ui)
        self.internet_page.run_with_args.connect(self.run_script_with_args)
        self.pages.addWidget(self.internet_page)

        self.hard_page = HardPage(self.scripts_dir)
        self.pages.addWidget(self.hard_page)

        self.performance_page = PerformancePage(self.scripts_dir, self.assets_dir)
        self.pages.addWidget(self.performance_page)

        self.checkup_page = CheckupPage(self.scripts_dir)
        self.pages.addWidget(self.checkup_page)

        self.win_page = WindowsOptimizePage(self.scripts_dir)
        self.pages.addWidget(self.win_page)

        self.cleaner_page = CleanerPage(self.scripts_dir)
        self.pages.addWidget(self.cleaner_page)

        self.ram_page = RamOptimizePage(self.scripts_dir)
        self.pages.addWidget(self.ram_page)

        self.gpu_page = GPUPage(self.scripts_dir, self.assets_dir)
        self.pages.addWidget(self.gpu_page)

        self.cpu_page = CpuOptimizerPage(self.scripts_dir, self.assets_dir)
        self.pages.addWidget(self.cpu_page)

        self.monitor_page = MonitorPage(self.scripts_dir, self.assets_dir)
        self.pages.addWidget(self.monitor_page)

        # ======================= GAMES TAB (HUB + BROWSER) =======================
        self.games_stack = QStackedWidget()

        # Page 0 = Hub (choose Games / Boost)
        self.games_hub = GamesHubPage(self.scripts_dir, self.assets_dir)
        self.games_stack.addWidget(self.games_hub)

        # Page 1 = Game Browser (posters + next/back)
        self.games_browser = GamesBrowser(self.assets_dir)
        self.games_browser.game_selected.connect(self.open_game_settings)
        self.games_stack.addWidget(self.games_browser)

        # Page 2 = Game Settings Dialog
        self.where_winds_meet_dialog = WhereWindsMeetDialog(self, assets_dir=self.assets_dir, scripts_dir=self.scripts_dir)

        # Connect card click to switch to browser
        self.games_hub.card_games.clicked.connect(lambda: self.games_stack.setCurrentIndex(1))

        # Connect back buttons to return to hub
        self.games_browser.btn_back.clicked.connect(self.prev_game_page)
        self.games_browser.btn_hub.clicked.connect(lambda: self.games_stack.setCurrentIndex(0))
        self.games_browser.back_to_hub.connect(lambda: self.games_stack.setCurrentIndex(0))

        # ✅ Start always from hub page
        self.games_stack.setCurrentIndex(0)

        self.pages.addWidget(self.games_stack)
        self.games_stack_index = self.pages.count() - 1

        self.setup_page = SetupPage()
        self.pages.addWidget(self.setup_page)

        self.specs_page = SpecsPage(self.assets_dir)
        self.pages.addWidget(self.specs_page)

        self.help_page = HelpCenterPage()
        self.pages.addWidget(self.help_page)

        c_lay.addWidget(self.pages, 1)
        main.addWidget(content, 1)

        # --- Connect single script runs ---
        self.internet_page.run_requested.connect(self.run_script_from_ui)
        self.hard_page.run_requested.connect(self.run_script_from_ui)
        self.hard_page.toast_requested.connect(self.toast)
        self.performance_page.run_requested.connect(self.run_script_from_ui)
        self.checkup_page.run_requested.connect(self.run_script_from_ui)
        self.checkup_page.run_with_args.connect(self.run_script_with_args)
        self.win_page.run_requested.connect(self.run_script_from_ui)
        self.win_page.run_with_args.connect(self.run_script_with_args)
        self.gpu_page.run_requested.connect(self.run_script_from_ui)
        self.cpu_page.run_requested.connect(self.run_script_from_ui)
        self.ram_page.run_requested_multi.connect(self.run_multiple_scripts)

        # --- Games hub boost script ---
        self.games_hub.run_requested.connect(self.run_script_from_ui)
        self.btn_terminal.clicked.connect(lambda: (self.live_terminal.show(), self.live_terminal.raise_()))

        # events
        self.btn_home.clicked.connect(lambda: self.switch_to(self.pages.widget(0)))
        self.btn_net.clicked.connect(lambda: self.switch_to(self.internet_page))
        self.btn_hard.clicked.connect(lambda: self.switch_to(self.hard_page))
        self.btn_perf.clicked.connect(lambda: self.switch_to(self.performance_page))
        self.btn_checkup.clicked.connect(lambda: self.switch_to(self.checkup_page))
        self.btn_win.clicked.connect(lambda: self.switch_to(self.win_page))
        self.btn_cleaner.clicked.connect(lambda: self.switch_to(self.cleaner_page))
        self.btn_ram.clicked.connect(lambda: self.switch_to(self.ram_page))
        self.btn_gpu.clicked.connect(lambda: self.switch_to(self.gpu_page))
        self.btn_cpu.clicked.connect(lambda: self.switch_to(self.cpu_page))
        self.btn_monitor.clicked.connect(lambda: self.switch_to(self.monitor_page))
        self.btn_games.clicked.connect(lambda: self.switch_to(self.pages.widget(self.games_stack_index)))
        self.btn_setup.clicked.connect(lambda: self.switch_to(self.setup_page))
        self.btn_specs.clicked.connect(lambda: self.switch_to(self.specs_page))
        self.btn_help.clicked.connect(lambda: self.switch_to(self.help_page))

        self.min_btn.clicked.connect(self.showMinimized)
        self.close_btn.clicked.connect(self.close)

        self.switch_page(0)


        # drag
        self._drag_pos = None

        # runner
        self.runner = None
        self.multi_queue = []

        # ================= SECURITY HARD MODE =================
        try:
            hwnd = int(self.winId())
            enable_exclude_from_capture(hwnd)
        except:
            pass

        self._security_timer = QTimer(self)
        self._security_timer.timeout.connect(self._security_check)
        self._security_timer.start(1500)  # كل 1.5 ثانية

        QTimer.singleShot(300, self._apply_capture_protection)
        
        # ================= ANTI-CAPTURE RE-ENABLE (Every 10s) =================
        self.capture_timer = QTimer(self)
        self.capture_timer.timeout.connect(self._reapply_capture_protection)
        self.capture_timer.start(10000)  # كل 10 ثواني
        
        # ================= FAST GUARD CHECK (Every 1s - Screenshot tools) =================
        self.fast_guard_timer = QTimer(self)
        self.fast_guard_timer.timeout.connect(self.fast_guard_check)
        self.fast_guard_timer.start(1000)  # كل ثانية
        
        # ================= PERIODIC SESSION RE-CHECK =================
        self.start_periodic_recheck()

    def start_periodic_recheck(self):
        """Start periodic session validation timer - runs only once"""
        if getattr(self, "periodic_timer_started", False):
            return
        self.periodic_timer_started = True

        self.recheck_timer = QTimer(self)
        self.recheck_timer.timeout.connect(self.periodic_recheck)
        # ✅ PRODUCTION: 2 minutes interval (120000 ms)
        self.recheck_timer.start(10000)  # كل دقيقتين
        print("✅ Periodic re-check started (every 2 minutes)")

    def periodic_recheck(self):
        """Lightweight periodic session check - validates session.json only"""
        print("🔁 Periodic re-check running...")

        base_dir = BASE_DIR
        session_path = SESSION_PATH

        # ✅ Check if session.json exists
        if not os.path.exists(session_path):
            print("❌ PERIODIC CHECK: session.json missing")
            discord_alert("VALHALLA SECURITY ⚠️", "❌ Session file missing (possible bypass)")
            hard_kill()
            return

        # ✅ Try to read session.json
        try:
            with open(session_path, "r", encoding="utf-8") as f:
                sess = json.load(f)
        except Exception as e:
            print(f"❌ PERIODIC CHECK: session.json corrupted - {e}")
            discord_alert("VALHALLA SECURITY ⚠️", "❌ Session file corrupted")
            hard_kill()
            return

        # ✅ Validate username exists
        username = sess.get("username")
        if not username:
            print("❌ PERIODIC CHECK: Invalid session structure")
            discord_alert("VALHALLA SECURITY ⚠️", "❌ Invalid session structure")
            hard_kill()
            return

        # ✅ OPTIONAL: Server-side recheck (KeyAuth) - DEPRECATED
        # fetch_user_data() removed - using license verify in periodic_recheck() instead

        print("✅ Periodic re-check OK")

    def show_ticket_dialog(self, tool_name: str, file_name: str):
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
        from PySide6.QtCore import Qt

        dlg = QDialog(self)
        dlg.setModal(True)
        dlg.setFixedSize(420, 220)
        dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dlg.setObjectName("ValhallaDialog")

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # 🔴 Title
        title = QLabel("VALHALLA")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: 700;
            }
        """)
        layout.addWidget(title)

        # ℹ️ Message (includes file name)
        msg = QLabel(
            f"<b>{tool_name}</b><br><br>"
            "This tool is not available for direct download.<br>"
            "Please ask for this app in your <b>support ticket</b>.<br><br>"
            f"<span style='color:#ff8c1a;'>{file_name}</span>"
        )
        msg.setAlignment(Qt.AlignCenter)
        msg.setWordWrap(True)
        msg.setStyleSheet("""
            QLabel {
                color: #dcdcdc;
                font-size: 13px;
            }
        """)
        layout.addWidget(msg)

        layout.addStretch(1)

        # 🟠 OK Button
        btn = QPushButton("OK")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(42)
        btn.clicked.connect(dlg.accept)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #ff8c1a;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                color: black;
            }
            QPushButton:hover {
                background-color: #ffa64d;
            }
        """)
        layout.addWidget(btn)

        dlg.setStyleSheet("""
            QDialog#ValhallaDialog {
                background-color: #0f0f14;
                border-radius: 12px;
            }
        """)

        dlg.exec()

    def install_tool(self, key):
        handle_install(key)

    def start_direct_download(self, tool, key=None):
        # Disabled: MainWindow must not perform direct install logic.
        # All install actions are delegated to the central router `handle_install`.
        print("⚠ MainWindow.start_direct_download disabled; delegating to handle_install")
        return

    def download_with_progress(self, url: str, save_path: str):
        # Disabled: no direct download logic should run from MainWindow.
        print("⚠ MainWindow.download_with_progress disabled; use router instead")
        raise RuntimeError("MainWindow download logic disabled; call handle_install instead")

    def keyauth_silent_login(self, username: str, password: str) -> bool:
        """Silently validate user credentials with KeyAuth"""
        try:
            from keyauth_config import keyauthapp
            
            # ✅ محاولة عمل login صامت
            keyauthapp.login(username, password)
            
            # لو وصلنا هنا = success
            return True
            
        except Exception as e:
            print(f"❌ Silent KeyAuth login failed: {e}")
            return False

    def return_to_login(self):
        """Close main window and return to LoginWindow"""
        try:
            from login import LoginWindow
            # show login window
            self.close()
            lw = LoginWindow()
            lw.show()
        except Exception as e:
            print(f"Failed to return to login: {e}")

    def _apply_capture_protection(self):
        """
        ✅ Apply initial window capture exclusion protection
        Uses official Windows API: SetWindowDisplayAffinity with WDA_EXCLUDEFROMCAPTURE
        """
        try:
            hwnd = int(self.winId())
            result = CaptureProtectionManager.enable_exclude_from_capture(hwnd, enable=True)
            
            if result:
                # Start continuous monitoring
                CaptureProtectionMonitor.start_monitoring(hwnd, check_interval=5)
                print("✅ Capture protection applied and monitoring started")
            else:
                print("⚠️ Initial capture protection setup failed")
        except Exception as e:
            print(f"❌ Failed to apply capture protection: {e}")

    def _reapply_capture_protection(self):
        """
        🛡️ Re-apply/verify anti-capture every 10 seconds (some apps try to bypass)
        This ensures protection stays active even if malicious apps try to reset it
        """
        try:
            hwnd = int(self.winId())
            
            # Check and restore if needed
            is_protected = CaptureProtectionMonitor.check_and_restore(hwnd)
            
            if is_protected:
                print("✅ Capture protection verified (check every 10s)")
            else:
                print("⚠️ Had to restore capture protection (bypass attempt detected?)")
        except Exception as e:
            print(f"⚠️ Capture protection re-apply failed: {e}")

    def fast_guard_check(self):
        """Fast check for screenshot/recording tools (every 1 second)"""
        try:
            from security_guard import detect_forbidden_process
            found = detect_forbidden_process()
            if found:
                print(f"❌ FAST GUARD: Forbidden tool detected: {found}")
                hard_kill()
                return
        except Exception as e:
            print(f"⚠️ Fast guard error: {e}")

    def _security_check(self):
        from security_guard import DEV_MODE, detect_forbidden_process, send_violation_report, DISCORD_WEBHOOK, get_public_ip, get_windows_hwid
        
        # ===== DEV MODE: Skip all security checks =====
        if DEV_MODE:
            return

        # ===== Check session.json exists first ======
        if not os.path.exists(SESSION_PATH):
            print("[SECURITY] session.json not found! Returning to login.")
            # Close security timer
            try:
                self._security_timer.stop()
            except:
                pass
            # Redirect to login
            self.switch_page(0)  # Assuming page 0 is login
            return

        # ===== Check for forbidden process =====
        found = detect_forbidden_process()
        if not found:
            return

        # stop timer once
        try:
            self._security_timer.stop()
        except:
            pass

        # ===== Unified Violation Handler =====
        FULL_SECURITY_VIOLATION(
            reason=f"Forbidden process detected: {found}",
            base_dir=BASE_DIR,
            webhook=DISCORD_WEBHOOK,
            title="🚫 FORBIDDEN PROCESS DETECTED"
        )

    def open_game_settings(self, game_name: str):
        # 🔥 Where Winds Meet (زي ما هو)
        if game_name == "Where Winds Meet":
            dlg = WhereWindsMeetDialog(self, assets_dir=self.assets_dir, scripts_dir=self.scripts_dir)
            dlg.exec()
            return

        # 🔥 Valorant (Popup مش Page)
        if game_name == "Valorant":
            dlg = ValorantDialog(self.assets_dir, self)
            dlg.exec()
            return

        # ❌ أي لعبة تانية لسه
        VAL_MSG(self, "VALHALLA", f"{game_name} is coming soon 🚧")

    def prev_game_page(self):
        self.games_browser.prev_page()

    def switch_page(self, idx: int):
        self.pages.setCurrentIndex(idx)
        for i, b in enumerate(self.nav_buttons):
            b.setChecked(i == idx)

    def on_engine_output(self, text):
        try:
            self.live_terminal.append_line(text)
            print(text.strip())
            
            lowered = text.lower()
            triggers = [
                "select option",
                "enter choice",
                "press any key",
                "type your choice",
                "choice:",
                "option:"
            ]
            if any(t in lowered for t in triggers):
                self.live_terminal.append_line("\n[WAITING FOR USER INPUT OR SCRIPT MENU]\n")
        except:
            pass

    def on_engine_finished(self, key, code):
        log(f"UI received completion: {key} -> {code}")
        
        if code == 0:
            self.live_terminal.append_line("\n  ✅ Task Done successfully!\n")
            self.success_runs += 1
        else:
            self.live_terminal.append_line(f"\n  ❌ Task finished with errors (code {code})\n")
            self.failed_runs += 1
            
        self.live_terminal.append_line("========================================\n")


    def watch_engine_state(self):
        try:
            if ENGINE.process and ENGINE.process.state() != ENGINE.process.NotRunning:
                pass
        except:
            pass

    def toast(self, msg, kind="info", side="right"):
        from login import Toast
        t = Toast(self, msg, kind=kind, side=side)
        try:
            t.show_toast(duration=2500)
        except Exception:
            pass

    def print_test_summary(self):
        # log(f"TEST SUMMARY success={self.success_runs} failed={self.failed_runs}")
        pass

    def switch_to(self, widget: QWidget):
        self.pages.setCurrentWidget(widget)

        # ✅ Auto-refresh for pages that support it
        if hasattr(widget, "refresh_installed"):
            widget.refresh_installed()

        # ✅ Select correct button
        for b in self.nav_buttons:
            b.setChecked(False)

        if widget == self.cpu_page:
            self.btn_cpu.setChecked(True)
        elif widget == self.specs_page:
            self.btn_specs.setChecked(True)
        elif widget == self.gpu_page:
            self.btn_gpu.setChecked(True)
        elif widget == self.ram_page:
            self.btn_ram.setChecked(True)
        elif widget == self.cleaner_page:
            self.btn_cleaner.setChecked(True)
        elif widget == self.win_page:
            self.btn_win.setChecked(True)
        elif widget == self.checkup_page:
            self.btn_checkup.setChecked(True)
        elif widget == self.performance_page:
            self.btn_perf.setChecked(True)
        elif widget == self.hard_page:
            self.btn_hard.setChecked(True)
        elif widget == self.internet_page:
            self.btn_net.setChecked(True)
        elif widget == self.monitor_page:
            self.btn_monitor.setChecked(True)
        elif widget == self.games_stack:
            self.btn_games.setChecked(True)
        elif widget == self.setup_page:
            self.btn_setup.setChecked(True)
        else:
            self.btn_home.setChecked(True)

    def run_script_from_ui(self, script_key):
        self.run_script_with_args(script_key, None)

    def run_script_with_args(self, script_key, extra_args=None):
        import time
        if time.time() - getattr(self, "last_script_click", 0) < 0.7:
            return
        self.last_script_click = time.time()
        if not script_key:
            self.live_terminal.append_line("[NO SCRIPT ASSIGNED TO THIS BUTTON]\n")
            return

        low_key = str(script_key).lower().strip()
        if low_key in ["profile1", "profile2"]:
            self.live_terminal.show()
            self.live_terminal.raise_()
            self.live_terminal.append_line("[PROFILE SLOT EMPTY - NO PROFILE SCRIPT INSTALLED]\n")
            return

        # (Removed leftover Close button cleanup as it is no longer dynamically added)
        try:
            self.live_terminal.title.setText(f"⚡ {script_key.upper()}")
            self.live_terminal.show()
            self.live_terminal.raise_()
            self.live_terminal.clear_term()
            self.live_terminal.append_line(f"\n========== RUNNING {script_key} ==========\n")
            self.live_terminal.append_line("⏳ Applying optimizations, please wait...\n")
            ENGINE.run(script_key, extra_args=extra_args)
        except Exception as e:
            log(f"run_script_with_args failed: {e}", "ERROR")


    def run_multiple_scripts(self, script_keys):
        # log(f"MULTI BUTTON CLICK -> Requested Queue: {script_keys}")
        if ENGINE.process and ENGINE.process.state() != QProcess.ProcessState.NotRunning:
            try:
                ENGINE.process.kill()
            except:
                pass
        if not script_keys:
            return

        self.multi_queue = list(script_keys)
        self.run_next_script()

    def run_next_script(self):
        if not hasattr(self, "multi_queue") or not self.multi_queue:
            log("All queued scripts completed.")
            return

        next_key = self.multi_queue.pop(0)

        try:
            ENGINE.finished.disconnect(self._queue_continue)
        except:
            pass

        ENGINE.finished.connect(self._queue_continue)
        self.live_terminal.show()
        self.live_terminal.raise_()
        self.live_terminal.title.setText(f"VALHALLA EXECUTION OUTPUT :: {next_key}")
        self.live_terminal.append_line(f"\n========== RUNNING {next_key} ==========\n")
        ENGINE.run(next_key)

    def _queue_continue(self, key, code):
        self.run_next_script()

    def _on_all_scripts_done(self):
        """Called when all scripts have finished executing"""
        print("\n========== ALL SCRIPTS COMPLETE ==========\n")
        
        # Notify pages that scripts are done
        if hasattr(self, 'cleaner_page') and hasattr(self.cleaner_page, 'on_done'):
            self.cleaner_page.on_done()
        if hasattr(self, 'ram_page') and hasattr(self.ram_page, 'on_done'):
            self.ram_page.on_done()

    def on_script_ok(self, code: int, msg: str):
        current_page = self.pages.currentWidget()
        if hasattr(current_page, 'set_busy'):
            current_page.set_busy(False)
        else:
            self.internet_page.set_busy(False)

        # ✅ unlock RAM page
        if hasattr(current_page, "lock_all"):
            current_page.lock_all(False)

        VAL_MSG(self, "VALHALLA", "Finished ✅\nYou can run another option now.", "success")

    def on_script_fail(self, code: int, err: str):
        current_page = self.pages.currentWidget()
        if hasattr(current_page, 'set_busy'):
            current_page.set_busy(False)
        else:
            self.internet_page.set_busy(False)

        # ✅ unlock RAM page
        if hasattr(current_page, "lock_all"):
            current_page.lock_all(False)

        VAL_MSG(self, "VALHALLA", f"Failed ❌\n\n{err}", "error")

    def open_terminal_tool(self, script, title):
        """Opens a script in a dedicated interactive terminal dialog (GUI Style)"""
        # Ensure path is absolute
        if not os.path.isabs(script):
            full_path = os.path.join(self.scripts_dir, script)
        else:
            full_path = script

        # Use the PowerShellGuiTerminal (The "sweet" GUI one)
        dlg = PowerShellGuiTerminal(full_path, self)
        dlg.show()
        # Note: PowerShellGuiTerminal handles its own execution in start()

    # Dragging frameless
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

def download_from_gdrive(file_id, save_path):
    import requests

    session = requests.Session()
    url = "https://docs.google.com/uc?export=download"

    r = session.get(url, params={"id": file_id}, stream=True, allow_redirects=True)

    if "text/html" in r.headers.get("Content-Type", ""):
        for k, v in r.cookies.items():
            if k.startswith("download_warning"):
                r = session.get(
                    url,
                    params={"id": file_id, "confirm": v},
                    stream=True,
                    allow_redirects=True
                )
                break

    if "text/html" in r.headers.get("Content-Type", ""):
        raise Exception("Google Drive blocked download")

    with open(save_path, "wb") as f:
        for chunk in r.iter_content(1024 * 256):
            if chunk:
                f.write(chunk)


if __name__ == "__main__":
    # Running as script should not auto-launch the GUI when used as a module.
    # The application should be started from `login.py` after authentication.
    print("main_app executed as script; not launching GUI.")
