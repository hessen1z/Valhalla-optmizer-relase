from PySide6.QtWidgets import *
from PySide6.QtCore import *
import os

class RamMenuGUI(QDialog):

    def __init__(self, scripts_dir, parent=None):
        super().__init__(parent)

        self.scripts_dir = scripts_dir
        self.process = None

        self.setWindowTitle("VALHALLA RAM MENU")
        self.resize(500, 600)

        # frameless & translucent (match main window style)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # support dragging
        def _mousePress(e):
            if e.button() == Qt.LeftButton:
                self.dragPos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
        def _mouseMove(e):
            if e.buttons() == Qt.LeftButton:
                self.move(e.globalPosition().toPoint() - self.dragPos)
        self.mousePressEvent = _mousePress
        self.mouseMoveEvent = _mouseMove

        self.setStyleSheet("""
        QDialog{
            background:#0b0b0b;
            color:white;
        }
        QPushButton{
            background:#990000;
            border:none;
            padding:12px;
            font-weight:bold;
        }
        QPushButton:hover{
            background:#cc0000;
        }
        QTextEdit{
            background:#000;
            color:#0f0;
            font-family:Consolas;
            font-size:11px;
            border:1px solid #333;
            border-radius:4px;
        }
        """)

        layout = QVBoxLayout(self)

        title = QLabel("RAM / SYSTEM MENU")
        title.setStyleSheet("font-size:22px;font-weight:800;")
        layout.addWidget(title)

        # ===== Output Console =====
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumHeight(200)
        layout.addWidget(self.console)

        # ===== Buttons =====
        layout.addWidget(self.make_btn("Create Restore Point", self.restore))
        layout.addWidget(self.make_btn("Backup Registry", self.backup))
        layout.addWidget(self.make_btn("Apply Win32 Priority", self.win32))
        layout.addWidget(self.make_btn("Taskbar Cleanup", self.taskbar))
        layout.addWidget(self.make_btn("Disable Notifications", self.notif))
        layout.addWidget(self.make_btn("Disable Widgets", self.widgets))

    # ================= BUTTON FACTORY =================
    def make_btn(self, text, func):
        btn = QPushButton(text)
        btn.clicked.connect(func)
        return btn

    # ================= APPEND OUTPUT =================
    def append_output(self, text):
        """Append text to console output"""
        self.console.moveCursor(self.console.textCursor().End)
        self.console.insertPlainText(text)
        self.console.moveCursor(self.console.textCursor().End)

    # ================= RUN SCRIPT (QPROCESS - Inside GUI) =================
    def run_script(self, name):
        from core.command_engine import ENGINE
        from core.logger import log
        try:
            ENGINE.run(name)
        except Exception as e:
            log(f"RAM MENU run_script failed: {e}", "ERROR")

    # ================= ACTIONS =================
    def restore(self):
        self.run_script("restore_all.ps1")

    def backup(self):
        self.run_script("win backup-restor point cleaner.cmd")

    def win32(self):
        self.run_script("Regy.reg")

    def taskbar(self):
        self.run_script("taskbar_cleanup.ps1")

    def notif(self):
        self.run_script("disable_notification.ps1")

    def widgets(self):
        self.run_script("disable_widgets.ps1")
