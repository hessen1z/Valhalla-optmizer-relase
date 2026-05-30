import ctypes
import sys
import os

if sys.platform == "win32":
    myappid = "VALHALLA.OPTIMIZER.1.0"
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

import random
import math
import json
import time
from typing import TYPE_CHECKING

def ensure_admin():
    """Ensure the application is running with Administrator privileges.
    If not, re-launch itself elevated via UAC and exit the current process."""
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return True
    except:
        pass

    # Build the correct parameters for the elevated process
    if getattr(sys, 'frozen', False):
        params = " ".join([f'"{arg}"' for arg in sys.argv[1:]])
    else:
        params = " ".join([f'"{arg}"' for arg in sys.argv])

    # Use the script's directory as working directory so relative paths work
    cwd = os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv else os.getcwd()

    ret = ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        params,
        cwd,
        1   # SW_SHOWNORMAL
    )

    # ShellExecuteW returns a value > 32 on success
    if ret > 32:
        sys.exit(0)
    else:
        # UAC was denied or ShellExecute failed — inform the user
        ctypes.windll.user32.MessageBoxW(
            0,
            "VALHALLA Optimizer requires Administrator privileges.\n\n"
            "Please right-click the application and select\n"
            "'Run as Administrator'.",
            "⚠️ VALHALLA — Admin Required",
            0x30  # MB_ICONWARNING
        )
        sys.exit(1)

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QLineEdit, QFrame, QGraphicsDropShadowEffect,
    QMessageBox, QGraphicsOpacityEffect, QCheckBox
)
from PySide6.QtCore import Qt, QTimer, QRectF, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont, QPainter, QColor, QPen, QPainterPath, QRegion, QIcon

from core.path_manager import PATHS
from core.session_manager import SESSION
from core.security_core import SECURITY
from keyauth_config import keyauthapp
from security_guard import verify_manifest, hard_kill, security_violation, _mark_called_from_app, FULL_SECURITY_VIOLATION

def get_base_dir():
    """Get the correct base directory for both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_runtime_dir():
    """Get the runtime directory for session and security files"""
    base = os.path.join(os.getenv("APPDATA"), "VALHALLA")
    os.makedirs(base, exist_ok=True)
    return base

def get_verify_root():
    """Get the correct root directory for manifest verification in both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def get_scripts_dir():
    """Return the path to the bundled `scripts` folder, whether running from source or frozen.

    PyInstaller unpacks datas into `_MEIPASS` when frozen; otherwise we use the
    directory containing this file.  This avoids hard‑coded cwd dependencies.
    """
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "scripts")

# PyInstaller resource helper
def resource_path(relative):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative)

# ================= BASE DIRECTORY SETUP =================
BASE_DIR = PATHS.base_dir
RUNTIME_DIR = PATHS.runtime_dir

# Standardized resource paths (use these for packaging)
SCRIPTS_DIR = PATHS.scripts_dir
ASSETS_DIR = PATHS.assets_dir

def get_manifest_path():
    """Get the correct manifest path for both development and frozen (exe) environments"""
    if getattr(sys, 'frozen', False):
        # Inside exe → from _MEIPASS
        return os.path.join(sys._MEIPASS, "manifest.json")
    # Development time
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "manifest.json")

# ================= Mark security_guard as called from app =================
_mark_called_from_app()

if TYPE_CHECKING:
    from main_app import MainWindow

# ================= GLOBAL MANIFEST INTEGRITY CHECK (RUN ONCE) =================
# ✅ This check runs ONCE when login.py module is imported
# ❌ If manifest is tampered, the program dies immediately
_MANIFEST_VERIFIED = False

def _verify_on_startup():
    """Global manifest verification on login startup"""
    global _MANIFEST_VERIFIED
    
    if _MANIFEST_VERIFIED:
        return  # Already checked
    
    from security_guard import DISCORD_WEBHOOK
    
    verify_root = get_verify_root()
    manifest_path = get_manifest_path()
    
    ok, reason = SECURITY.verify_manifest()
    if not ok:
        FULL_SECURITY_VIOLATION(reason, BASE_DIR)
    
    _MANIFEST_VERIFIED = True
    print("✅ Manifest integrity verified on startup")
    # from core.logger import log
    # log("SECURITY CORE RUNNING IN DEV-PASS MODE", "WARN")


# ======================= TOAST NOTIFICATION =======================
class Toast(QFrame):
    def __init__(self, parent, text, kind="error", side="right"):
        super().__init__(parent)

        self.side = side
        self.setFixedSize(320, 55)

        colors = {
            "error":   ("rgba(255,60,60,0.20)", "rgba(255,60,60,0.55)"),
            "warning": ("rgba(255,180,0,0.18)", "rgba(255,180,0,0.55)"),
            "success": ("rgba(0,255,120,0.18)", "rgba(0,255,120,0.55)"),
            "info":    ("rgba(0,200,255,0.18)", "rgba(0,200,255,0.55)")
        }

        bg, border = colors.get(kind, colors["error"])

        self.setStyleSheet(f"""
            QFrame{{
                border-radius:16px;
                background:{bg};
                border:1px solid {border};
            }}
            QLabel{{
                color:white;
                font-size:12px;
                font-weight:800;
            }}
        """)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 10)

        self.label = QLabel(text)
        self.label.setWordWrap(True)
        lay.addWidget(self.label)

        self.anim_in = QPropertyAnimation(self, b"geometry")
        self.anim_in.setDuration(350)
        self.anim_in.setEasingCurve(QEasingCurve.OutCubic)

        self.anim_out = QPropertyAnimation(self, b"geometry")
        self.anim_out.setDuration(280)
        self.anim_out.setEasingCurve(QEasingCurve.InCubic)

    def show_toast(self, duration=2200):
        parent = self.parentWidget()
        if not parent:
            return

        w = parent.width()
        h = parent.height()

        y = 18
        x_final = w - self.width() - 18 if self.side == "right" else 18

        # Start خارج الشاشة
        x_start = w + 10 if self.side == "right" else -self.width() - 10

        start_rect = QRect(x_start, y, self.width(), self.height())
        final_rect = QRect(x_final, y, self.width(), self.height())
        out_rect = QRect(x_start, y, self.width(), self.height())

        self.setGeometry(start_rect)
        self.show()
        self.raise_()

        self.anim_in.stop()
        self.anim_in.setStartValue(start_rect)
        self.anim_in.setEndValue(final_rect)
        self.anim_in.start()

        def hide_later():
            self.anim_out.stop()
            self.anim_out.setStartValue(final_rect)
            self.anim_out.setEndValue(out_rect)
            self.anim_out.finished.connect(self.deleteLater)
            self.anim_out.start()

        QTimer.singleShot(duration, hide_later)

# ✅ لازم تعمل init مرة واحدة قبل أي حاجة
KEYAUTH_INITIALIZED = False

def auth_flow(username, password, license_key):
    license_key = license_key.strip()

    try:
        keyauthapp.login(username, password)

        # ✅ NOW ENFORCE LICENSE REQUIREMENTS
        if not license_key:
            return False, "License is required ❌"

        # Get license from KeyAuth user data
        info = getattr(keyauthapp, "user_data", {}).get("info", {}) if hasattr(keyauthapp, "user_data") else {}
        subs = info.get("subscriptions", [])
        real_license = None
        if subs:
            real_license = subs[0].get("key")

        if not real_license:
            return False, "No license bound to account ❌"

        if license_key != real_license:
            return False, "License mismatch ❌"

        return True, "Login success ✅"

    except Exception as e_login:
        return False, str(e_login)


def enforce_version(keyauthapp):
    """Check if client version matches server version requirement"""
    info = keyauthapp.user_data.get("info", {})
    server_ver = info.get("version") or info.get("min_version")
    local_ver = "1.0"

    if server_ver and local_ver != server_ver:
        from security_guard import send_violation_report
        base_dir = BASE_DIR
        from PySide6.QtWidgets import QApplication
        # try to grab login window handle if available
        hwnd_val = None
        try:
            app = QApplication.instance()
            if app:
                w = app.activeWindow()
                if w:
                    hwnd_val = int(w.winId())
        except:
            hwnd_val = None

        send_violation_report(
            base_dir=base_dir,
            title="OUTDATED VERSION",
            reason=f"Client {local_ver} != Server {server_ver}",
            hwnd=hwnd_val
        )
        sys.exit(0)

# ======================= MAIN CARD WITH DOTTED BORDER =======================
class MainCard(QFrame):
    def __init__(self, radius=18, parent=None):
        super().__init__(parent)
        self.radius = radius
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background:transparent; border:none;")

    def paintEvent(self, e):
        # ✅ مفيش أي overlay خالص
        pass


# ======================= STAR BACKGROUND (MOVING) =======================
class StarField(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.stars = []
        for _ in range(170):
            self.stars.append({
                "x": random.randint(0, 900),
                "y": random.randint(0, 520),
                "s": random.randint(1, 2),
                "a": random.randint(35, 120),
                "speed": random.uniform(0.3, 1.4)
            })

        # ✅ glow settings
        self.phase = 0
        self.glow_len = 180   # طول الجزء اللي ظاهر من البوردر
        self.radius = 18      # نفس rounded

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)

    def animate(self):
        # stars move
        for st in self.stars:
            st["y"] += st["speed"]
            if st["y"] > self.height():
                st["y"] = -5
                st["x"] = random.randint(0, self.width())
                st["speed"] = random.uniform(0.3, 1.4)
                st["a"] = random.randint(35, 120)

        # glow move
        self.phase += 6
        self.phase %= 800
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        # ✅ قص أي رسمة برا الحواف
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), self.radius, self.radius)
        p.setClipPath(clip)

        # ✅ base dark background
        p.fillRect(self.rect(), QColor(10, 14, 22))

        # ✅ red tint overlay (خفيف)
        p.fillRect(self.rect(), QColor(200, 0, 0, 10))

        # ✅ stars
        for st in self.stars:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, st["a"]))
            p.drawEllipse(int(st["x"]), int(st["y"]), st["s"], st["s"])

        # ===================== ✅ MOVING GLOW BORDER (SMOOTH) =====================
        rr = self.rect().adjusted(2, 2, -2, -2)

        border_path = QPainterPath()
        border_path.addRoundedRect(QRectF(rr), self.radius, self.radius)

        n = 800  # كل ما تزوده هيبقى أنعم
        start = int(self.phase) % n
        length = int(self.glow_len)  # طول الجزء المنور

        for i in range(length):
            t1 = ((start + i) % n) / n
            t2 = ((start + i + 1) % n) / n

            p1 = border_path.pointAtPercent(t1)
            p2 = border_path.pointAtPercent(t2)

            # fade (اقوى في النص)
            fade = i / length
            alpha = int(255 * (1 - abs(fade - 0.5) * 2))
            alpha = max(20, min(255, alpha))

            glow_pen = QPen(QColor(255, 70, 0, alpha), 2.4)
            glow_pen.setCapStyle(Qt.RoundCap)

            p.setPen(glow_pen)
            p.drawLine(p1, p2)


# ======================= LOGIN WINDOW =======================
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # ================= STARTUP MANIFEST VERIFICATION (ONE TIME) =================
        _verify_on_startup()

        # ================= SECURITY CHECK: FORBIDDEN PROCESSES =================
        from security_guard import detect_forbidden_process, FULL_SECURITY_VIOLATION, DISCORD_WEBHOOK
        
        forbidden = detect_forbidden_process()
        if forbidden:
            self.msg("VALHALLA", f"⚠️ Forbidden process detected: {forbidden}\n\nPlease close it and try again.")
            
            # Send security violation
            base_dir = BASE_DIR
            FULL_SECURITY_VIOLATION(
                reason=f"Forbidden process detected at login: {forbidden}",
                base_dir=base_dir,
                webhook=DISCORD_WEBHOOK,
                title="🚫 FORBIDDEN PROCESS AT LOGIN"
            )

        self.setFixedSize(900, 520)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

        self._drag_pos = None
        self.is_register_mode = False

        root = QWidget()
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(10, 10, 10, 10)

        # ✅ MAIN CARD
        card = MainCard(radius=18)
        outer.addWidget(card)

        main = QVBoxLayout(card)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        # STAR BG INSIDE CARD
        bg = StarField()
        bg.setFixedSize(900 - 20, 520 - 20)
        bg.setStyleSheet("border-radius:18px;")
        main.addWidget(bg)

        lay = QVBoxLayout(bg)
        lay.setContentsMargins(22, 16, 22, 16)
        lay.setSpacing(0)

        # TOP BAR
        top = QHBoxLayout()
        top.setSpacing(10)

        logo = QLabel("VALHALLA")
        logo.setStyleSheet("""
            color:white;
            font-size:16px;
            font-weight:950;
            background:transparent;
            border:none;
            padding:0px;
        """)
        tm = QLabel("™")
        tm.setStyleSheet("""
            color:rgb(255,70,70);
            font-size:14px;
            font-weight:900;
            background:transparent;
            border:none;
            padding:0px;
        """)

        top.addWidget(logo)
        top.addWidget(tm)
        top.addStretch(1)

        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(36, 30)
        close_btn.setStyleSheet("""
            QPushButton{
                border:none;
                background:transparent;
                color:rgba(255,255,255,0.55);
                font-size:14px;
                font-weight:900;
            }
            QPushButton:hover{ color:white; }
        """)
        close_btn.clicked.connect(self.close)

        top.addWidget(close_btn)
        lay.addLayout(top)

        lay.addStretch(1)

        # FREE CONTENT CENTER
        center = QVBoxLayout()
        center.setSpacing(12)
        center.setAlignment(Qt.AlignCenter)

        # ===================== TITLE (WITH GLOW + OPT RED) =====================
        title = QLabel("""
<span style="color:white;">VALHALLA </span><span style="color:rgb(255,90,0);">OPT</span><span style="color:white;">MIZER LOGIN</span>
""")
        title.setAlignment(Qt.AlignCenter)
        title.setTextFormat(Qt.RichText)
        title.setStyleSheet("""
            QLabel{
                font-size:34px;
                font-weight:950;
                letter-spacing:1px;
                background:transparent;
            }
        """)

        # 🔥 Glow effect (موحد على كل النص)
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(45)
        glow.setOffset(0, 0)
        glow.setColor(QColor(255, 120, 40, 200))

        title.setGraphicsEffect(glow)

        center.addWidget(title)

        # ✅ Username input (بدون Label فوق)
        self.user = QLineEdit()
        self.user.setFixedWidth(520)
        self.user.setFixedHeight(44)
        self.user.setAlignment(Qt.AlignCenter)
        self.user.setPlaceholderText("Username")
        self.user.setStyleSheet("""
            QLineEdit{
                border:none;
                background:rgba(0,0,0,0.25);
                border-radius:10px;
                border:1px solid rgba(255,255,255,0.08);
                color:white;
                font-size:14px;
                font-weight:800;
                padding:6px 10px;
                outline:none;
            }
            QLineEdit:focus{
                border:1px solid rgba(255,70,0,0.55);
                background:rgba(0,0,0,0.30);
                outline:none;
            }
        """)
        center.addWidget(self.user)

        # ✅ Password input (بدون Label فوق)
        self.passw = QLineEdit()
        self.passw.setFixedWidth(520)
        self.passw.setFixedHeight(44)
        self.passw.setAlignment(Qt.AlignCenter)
        self.passw.setEchoMode(QLineEdit.Password)
        self.passw.setPlaceholderText("Password")
        self.passw.setStyleSheet("""
            QLineEdit{
                border:none;
                background:rgba(0,0,0,0.25);
                border-radius:10px;
                border:1px solid rgba(255,255,255,0.08);
                color:white;
                font-size:14px;
                font-weight:800;
                padding:6px 10px;
                outline:none;
            }
            QLineEdit:focus{
                border:1px solid rgba(255,70,0,0.55);
                background:rgba(0,0,0,0.30);
                outline:none;
            }
        """)
        center.addWidget(self.passw)

        # ✅ License input (نفس مكانها - بدون Label فوق)
        self.key = QLineEdit()
        self.key.setFixedWidth(520)
        self.key.setFixedHeight(44)
        self.key.setAlignment(Qt.AlignCenter)
        self.key.setPlaceholderText("License Key")
        self.key.setStyleSheet("""
            QLineEdit{
                border:none;
                background:rgba(0,0,0,0.25);
                border-radius:10px;
                border:1px solid rgba(255,255,255,0.08);
                color:white;
                font-size:14px;
                font-weight:800;
                padding:6px 10px;
                outline:none;
            }
            QLineEdit:focus{
                border:1px solid rgba(255,70,0,0.55);
                background:rgba(0,0,0,0.30);
                outline:none;
            }
        """)
        center.addWidget(self.key)

        self.btn_login = QPushButton("Sign in")
        self.btn_login.setCursor(Qt.PointingHandCursor)
        self.btn_login.setFixedWidth(520)
        self.btn_login.setFixedHeight(54)
        self.btn_login.setStyleSheet("""
            QPushButton{
                border:none;
                border-radius:12px;
                background:qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgb(180,0,0),
                    stop:0.5 rgb(255,70,0),
                    stop:1 rgb(120,0,0)
                );
                color:white;
                font-size:14px;
                font-weight:950;
            }
            QPushButton:hover{
                background:qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgb(220,0,0),
                    stop:0.5 rgb(255,90,0),
                    stop:1 rgb(150,0,0)
                );
            }
            QPushButton:pressed{
                background:rgb(110,0,0);
            }
        """)
        center.addWidget(self.btn_login)

        # ✅ Toggle Auth Mode Label
        self.toggle_mode = QLabel("Don't have an account? <span style='color:#ff5a1f;'>Register</span>")
        self.toggle_mode.setAlignment(Qt.AlignCenter)
        self.toggle_mode.setCursor(Qt.PointingHandCursor)
        self.toggle_mode.setStyleSheet("""
            QLabel{
                color: rgba(255,255,255,170);
                font-size: 12px;
                margin-top: 6px;
            }
            QLabel:hover{
                color: rgba(255,255,255,220);
            }
        """)
        self.toggle_mode.mousePressEvent = self.toggle_auth_mode
        center.addWidget(self.toggle_mode)

        lay.addLayout(center)
        lay.addStretch(1)

        footer = QHBoxLayout()
        footer.setSpacing(10)

        # ✅ Consent checkbox (no overlay, just permission)
        self.chk_consent = QCheckBox("VALHALLA")
        self.chk_consent.setCursor(Qt.PointingHandCursor)
        self.chk_consent.setStyleSheet("""
            QCheckBox{
                color:rgba(255,255,255,0.35);
                font-size:10px;
                font-weight:800;
                background:transparent;
                padding:0px;
            }
            QCheckBox::indicator{
                width:14px;
                height:14px;
                border-radius:4px;
                border:1px solid rgba(255,255,255,0.15);
                background:rgba(0,0,0,0.20);
            }
            QCheckBox::indicator:checked{
                border:1px solid rgba(255,90,31,0.70);
                background:rgba(255,90,31,0.30);
            }
        """)

        # ✅ Load saved value
        sec = self.load_security_settings()
        self.chk_consent.setChecked(bool(sec.get("allow_violation_screenshot", False)))

        # ✅ Save when toggled
        self.chk_consent.toggled.connect(lambda v: self.save_security_settings(v))

        footer.addWidget(self.chk_consent)
        footer.addStretch(1)

        credit = QLabel("Made by Hessensen")
        credit.setStyleSheet("""
            color:rgba(255,255,255,0.25);
            font-size:10px;
            font-weight:700;
            background:transparent;
            border:none;
            padding:0px;
        """)
        footer.addWidget(credit)

        lay.addLayout(footer)

        self.btn_login.clicked.connect(self.login_clicked)
        self.user.returnPressed.connect(self.login_clicked)
        self.passw.returnPressed.connect(self.login_clicked)
        self.key.returnPressed.connect(self.login_clicked)

        # ✅ تطبيق window mask (rounded corners للنافذة كلها)
        QTimer.singleShot(0, self.apply_window_mask)

        self.session_file = os.path.join(RUNTIME_DIR, "session.json")
        self.settings_file = os.path.join(RUNTIME_DIR, "security_settings.json")

    def toggle_auth_mode(self, event=None):
        """Toggle between Login and Register mode"""
        self.is_register_mode = not self.is_register_mode

        if self.is_register_mode:
            self.btn_login.setText("Register")
            self.toggle_mode.setText("Already have an account? <span style='color:#ff5a1f;'>Sign in</span>")
        else:
            self.btn_login.setText("Sign in")
            self.toggle_mode.setText("Don't have an account? <span style='color:#ff5a1f;'>Register</span>")

    def load_session(self):
        try:
            if not os.path.exists(self.session_file):
                return None
            with open(self.session_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return None

    def load_security_settings(self):
        try:
            if not os.path.exists(self.settings_file):
                return {"allow_violation_screenshot": False}
            with open(self.settings_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "allow_violation_screenshot" not in data:
                data["allow_violation_screenshot"] = False
            return data
        except:
            return {"allow_violation_screenshot": False}

    def save_security_settings(self, allow: bool):
        try:
            data = {"allow_violation_screenshot": bool(allow)}
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except:
            pass

    def apply_window_mask(self):
        """قص النافذة على شكل rounded rect"""
        radius = 18
        rect = self.rect()

        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), radius, radius)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))

    def msg(self, title, text):
        QMessageBox.information(self, title, text)

    def toast(self, msg, kind="error", side="right"):
        # ✅ عرض رسالة Toast بدل QMessageBox
        t = Toast(self, msg, kind=kind, side=side)
        t.show_toast()

    def save_session(self, username, password: str = ""):
        SESSION.save(username, {
            "hwid": getattr(keyauthapp, "user_data", {}).get("hwid", "N/A"),
            "ip": getattr(keyauthapp, "user_data", {}).get("ip", "N/A")
        })

    def save_session_full(self, username, info: dict, password: str = ""):
        SESSION.save(username, {
            "hwid": getattr(keyauthapp, "user_data", {}).get("hwid", "N/A"),
            "ip": getattr(keyauthapp, "user_data", {}).get("ip", "N/A")
        })

    def read_user_info(self):
        try:
            if not os.path.exists(self.session_file):
                return {}
            with open(self.session_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def tamper_kill(self, reason):
        from security_guard import DISCORD_WEBHOOK

        FULL_SECURITY_VIOLATION(
            reason=reason,
            base_dir=BASE_DIR,
            webhook=DISCORD_WEBHOOK,
            title="🔒 MANIFEST TAMPER DETECTED"
        )


    def fade_to_main_gui(self):
        # ✅ Fade Out Login
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)

        self.anim_out = QPropertyAnimation(self.effect, b"opacity")
        self.anim_out.setDuration(400)
        self.anim_out.setStartValue(1.0)
        self.anim_out.setEndValue(0.0)
        self.anim_out.setEasingCurve(QEasingCurve.InOutCubic)

        def open_main():
            # ✅ افتح الـ MainWindow
            from main_app import MainWindow

            self.main = MainWindow()
            self.main.show()
            
            # ✅ START PERIODIC RECHECK TIMER (بعد ما الـ GUI تفتح)
            self.main.start_periodic_recheck()

            # ✅ Fade In MainWindow
            eff2 = QGraphicsOpacityEffect(self.main)
            self.main.setGraphicsEffect(eff2)

            self.anim_in = QPropertyAnimation(eff2, b"opacity")
            self.anim_in.setDuration(450)
            self.anim_in.setStartValue(0.0)
            self.anim_in.setEndValue(1.0)
            self.anim_in.setEasingCurve(QEasingCurve.InOutCubic)

            self.anim_in.start()

            # ✅ اقفل اللوجن بعد ما يفتح
            self.close()

        self.anim_out.finished.connect(open_main)
        self.anim_out.start()

    def login_clicked(self):
        # ✅ Must accept consent to enable security screenshot feature
        if not self.chk_consent.isChecked():
            self.toast("⚠️ check Valhalla box", "warning")
            return

        username = self.user.text().strip()
        password = self.passw.text().strip()
        license_key = self.key.text().strip()

        # ✅ Auto add prefix KEYAUTH-
        if license_key and not license_key.upper().startswith("KEYAUTH-"):
            license_key = "KEYAUTH-" + license_key

        if not username or not password:
            self.toast("⚠️ Enter username + password", "warning")
            return

        try:
            # ✅ Register Mode
            if self.is_register_mode:
                if not license_key:
                    self.toast("⚠️ License Key required", "warning")
                    return

                keyauthapp.register(username, password, license_key)

                # ✅ Enforce version check
                enforce_version(keyauthapp)

                # ✅ Save KeyAuth user info to session
                try:
                    info = keyauthapp.user_data.__dict__ if hasattr(keyauthapp, "user_data") else {}
                    # Save session info (without persisting runtime password)
                    self.save_session_full(username, info, password)
                    # ✅ حفظ الباسورد في الذاكرة فقط (مش في session.json)
                    import main_app
                    main_app.RUNTIME_PASSWORD = password
                except:
                    self.save_session(username)

                time.sleep(0.4)  # ✅ تأخير صغير لضمان كتابة الـ session
                self.toast("✅ Account created ✅", "success")
                QTimer.singleShot(900, self.fade_to_main_gui)
                return

            # ✅ Login Mode
            ok, msg = auth_flow(username, password, license_key)

            if not ok:
                self.toast(msg, "error")
                return
            
            # ✅ Enforce version check
            enforce_version(keyauthapp)
            
            # ✅ Save KeyAuth user info to session
            try:
                info = keyauthapp.user_data.__dict__ if hasattr(keyauthapp, "user_data") else {}
                self.save_session_full(username, info, password)
                # ✅ حفظ الباسورد في الذاكرة فقط (مش في session.json)
                import main_app
                main_app.RUNTIME_PASSWORD = password
            except:
                self.save_session(username)
            
            time.sleep(0.4)  # ✅ تأخير صغير لضمان كتابة الـ session
            self.toast("✅ Welcome back ✅", "success")
            QTimer.singleShot(900, self.fade_to_main_gui)

        except Exception as e:
            self.toast(f"❌ {e}", "error")

    # DRAG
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


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QIcon
    import sys

    ensure_admin()
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(resource_path("assets/val.ico")))
    
    # Set application icon

    win = LoginWindow()
    win.show()

    sys.exit(app.exec())
