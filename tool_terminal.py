from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import subprocess
import sys
import os

# DEPRECATED - Do not use ToolTerminal in main flow, use CommandEngine instead.
def debug_log(msg):
    """Print debug messages with VALHALLA prefix to stdout"""
    print(f"[VALHALLA DEBUG] {msg}", flush=True)


# ======================= SMART OUTPUT ANALYZER =======================
def analyze_output_line(line):
    """Analyze a line from script output and return formatted debug message"""
    if "[OK]" in line or "✓" in line or "Success" in line:
        return f"✅ SUCCESS → {line.strip()}"
    elif "[WARN]" in line or "Warning" in line or "cautious" in line.lower():
        return f"⚠ WARNING → {line.strip()}"
    elif "Failed" in line or "Error" in line or "[ERROR]" in line:
        return f"❌ FAILED → {line.strip()}"
    elif "UnauthorizedAccessException" in line or "Access Denied" in line:
        return f"🔒 PERMISSION_ERROR → {line.strip()}"
    elif "admin" in line.lower() or "elevate" in line.lower():
        return f"⚠ NEED_ADMIN → {line.strip()}"
    return None


class ToolTerminal(QDialog):
    def __init__(self, script_path, title="VALHALLA TOOL", parent=None):
        super().__init__(parent)

        # ===== PREMIUM POPUP WINDOW =====
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.Dialog |
            Qt.WindowStaysOnTopHint
        )

        # ===== BIG SIZE =====
        self.resize(1100, 700)

        # ===== CENTER ON SCREEN =====
        screen = QGuiApplication.primaryScreen().geometry()
        self.move(
            screen.center().x() - self.width() // 2,
            screen.center().y() - self.height() // 2
        )

        # ===== DARK OVERLAY EFFECT =====
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.setStyleSheet("""
QDialog {
    background-color: rgba(0,0,0,0.96);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
}

/* ===== TEXT DEFAULT ===== */
QLabel {
    color: white;
}

/* ===== TERMINAL CONSOLE ===== */
QTextEdit{
    background-color: #000000;
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 10px;
    font-family: Consolas;
    font-size: 13px;
}

/* ===== INPUT BOX ===== */
QLineEdit{
    background: #050505;
    color: white;
    border: 1px solid rgba(255,0,0,0.35);
    border-radius: 10px;
    padding-left: 12px;
    font-size: 13px;
}

QLineEdit:focus{
    border: 1px solid rgba(255,0,0,0.75);
}

/* ===== BUTTON ===== */
QPushButton{
    background: rgba(255,0,0,0.35);
    border-radius: 10px;
    color: white;
    font-weight: 800;
}

QPushButton:hover{
    background: rgba(255,0,0,0.65);
}

/* ===== PROGRESS BAR ===== */
QProgressBar{
    background:#050505;
    border-radius:8px;
    text-align:center;
    color:white;
}

QProgressBar::chunk{
    background:#00ff88;
    border-radius:8px;
}
""")

        self.script_path = script_path
        self.setWindowTitle(title)

        lay = QVBoxLayout(self)

        # Title (top bar with close)
        top = QHBoxLayout()

        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet("font-size:16px; font-weight:800; color:white;")

        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(32, 32)
        self.btn_close.clicked.connect(self.close)

        top.addWidget(self.title_lbl)
        top.addStretch()
        top.addWidget(self.btn_close)

        lay.addLayout(top)

        # Status
        self.status = QLabel("Starting...")
        self.status.setStyleSheet("color:rgba(255,255,255,0.7);")
        lay.addWidget(self.status)

        # Progress
        self.progress = QProgressBar()
        self.progress.setRange(0,0)
        lay.addWidget(self.progress)

        # Terminal output
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet("""
            QTextEdit{
                background:#000;
                border:1px solid rgba(255,255,255,0.1);
                font-family: Consolas;
                font-size: 12px;
            }
        """)
        lay.addWidget(self.console, 1)

        # ===== Input Row (Input + Send Button) =====
        input_row = QHBoxLayout()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type here (e.g. 1, 2, Y, N)")
        self.input.setMinimumHeight(36)

        self.input.setStyleSheet("""
QLineEdit{
    background: rgba(0,0,0,0.65);
    border:1px solid rgba(255,0,0,0.25);
    border-radius:8px;
    padding-left:12px;
    color:white;
    font-size:13px;
}
QLineEdit:focus{
    border:1px solid rgba(255,0,0,0.60);
}
""")

        # ===== SEND BUTTON =====
        self.btn_send = QPushButton("SEND")
        self.btn_send.setMinimumHeight(36)

        self.btn_send.setStyleSheet("""
QPushButton{
    background: rgba(255,0,0,0.35);
    border-radius:8px;
    color:white;
    font-weight:800;
}
QPushButton:hover{
    background: rgba(255,0,0,0.60);
}
""")

        self.btn_send.clicked.connect(self.send_input)
        try:
            self.input.returnPressed.disconnect()
        except Exception:
            pass

        input_row.addWidget(self.input)
        input_row.addWidget(self.btn_send)

        lay.addLayout(input_row)

        # Buttons (bottom)
        btn_row = QHBoxLayout()

        self.btn_close_bottom = QPushButton("Close")
        self.btn_close_bottom.setEnabled(False)
        self.btn_close_bottom.clicked.connect(self.close)

        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_close_bottom)
        lay.addLayout(btn_row)

        # pause main window periodic timer if present
        self.main_window = self.window()
        if hasattr(self.main_window, "timer"):
            try:
                self.main_window.timer.stop()
            except Exception:
                pass

        # initialize process handle (global to the instance)
        self.process = None

    # ================= PROCESS =================
    def run_process(self):

        # Check if script exists - validate before any file type check
        if not os.path.exists(self.script_path):
            debug_log(f"❌ Script Missing → {self.script_path}")
            self.console.append(f"❌ ERROR: Script file not found\n{self.script_path}")
            self.status.setText("❌ Script Not Found")
            self.progress.setRange(0, 1)
            self.progress.setValue(1)
            try:
                self.btn_close.setEnabled(True)
            except Exception:
                pass
            return

        debug_log(f"📂 Script Found → {self.script_path}")
        debug_log(f"⏳ Starting execution...")

        # Choose execution command based on file extension
        if self.script_path.lower().endswith(".ps1"):
            cmd = [
                "powershell",
                "-NoLogo",
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                # do NOT use -NoExit here; process runs hidden
                "-File", self.script_path
            ]

        elif self.script_path.lower().endswith(('.cmd', '.bat')):
            cmd = ["cmd", "/c", self.script_path]

        elif self.script_path.lower().endswith(".reg"):
            cmd = ["reg", "import", self.script_path]

        elif self.script_path.lower().endswith(".exe"):
            # allow launching executables directly
            cmd = [self.script_path]

        else:
            self.console.append("❌ Unknown file type")
            return

        # Log the command being executed
        debug_log(f"💻 Executing → {cmd[0]} {' '.join(cmd[1:])}")

        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        # allow sending stdin to the process
        self.process.setInputChannelMode(QProcess.ManagedInputChannel)

        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.finished)

        self.process.start(cmd[0], cmd[1:])
        self.status.setText("Running...")

        self.console.append("▶ Running...\n")

    # ================= OUTPUT =================
    def read_output(self):
        data = self.process.readAllStandardOutput().data().decode(errors="ignore")
        
        # ✅ SANITIZE PATHS
        try:
            from core.path_manager import PATHS
            data = data.replace(PATHS.base_dir, "[APP]")
            data = data.replace(PATHS.scripts_dir, "[SCRIPTS]")
            home = os.path.expanduser("~")
            data = data.replace(home, "[USER]")
            data = data.replace("\\", "/")
        except:
            pass

        # Analyze each line for important events
        for line in data.split('\n'):
            if line.strip():
                # Use smart analyzer to detect important messages
                formatted = analyze_output_line(line)
                if formatted:
                    debug_log(formatted)
        
        self.console.moveCursor(QTextCursor.End)
        self.console.insertPlainText(data)

    # ================= SEND INPUT =================
    def send_input(self):

        if not getattr(self, 'process', None):
            debug_log("⚠ No process running - cannot send input")
            return

        text = self.input.text()

        if text and self.process.state() == QProcess.Running:
            debug_log(f"⌨ User Input → {text}")
            self.process.write((text + "\r\n").encode())
            self.console.append(f"> {text}")
        elif text:
            debug_log(f"⚠ Process not running - input ignored: {text}")

        self.input.clear()


    # ================= FINISHED =================
    def finished(self):
        # Get exit code
        exit_code = self.process.exitCode() if self.process else -1
        if exit_code == 0:
            debug_log(f"✅ Process Completed Successfully (Exit Code: 0)")
            self.status.setText("✅ Script Finished")
        else:
            debug_log(f"⚠ Process Finished with Exit Code: {exit_code}")
            self.status.setText(f"⚠ Finished (Code: {exit_code})")

        self.progress.setRange(0, 1)
        self.progress.setValue(1)

        self.console.append("\n\nProcess finished.")
        try:
            self.btn_close.setEnabled(True)
        except Exception:
            pass

    def closeEvent(self, event):
        debug_log("🔴 Closing Terminal Dialog")
        if hasattr(self, "process") and self.process:
            try:
                if self.process.state() == QProcess.Running:
                    debug_log("⚠ Process still running - killing it")
                    self.process.kill()
                    self.process.waitForFinished(1000)
                    debug_log("✅ Process killed")
            except Exception as e:
                debug_log(f"❌ Error killing process: {e}")

        # ⭐ restart periodic recheck on the main window
        try:
            main = self.window()
            if hasattr(main, "timer"):
                try:
                    main.timer.start()
                except Exception:
                    pass
        except Exception:
            pass

        event.accept()

    # ===== Window drag support for frameless window =====
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(self.pos() + event.globalPosition().toPoint() - self.dragPos)
            self.dragPos = event.globalPosition().toPoint()

# ======================= HELPER FUNCTION =======================
def run_in_terminal(script_path: str, title: str = "VALHALLA TOOL"):
    """Convenience helper for running a script/executable inside a ToolTerminal dialog.
    The caller can simply import this and pass a path; a modal dialog will show output.
    """
    dlg = ToolTerminal(script_path, title)
    dlg.exec()