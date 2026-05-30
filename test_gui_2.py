import sys
import os
import time

sys.path.insert(0, r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA")

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QEventLoop, QProcess
from main_app import MainWindow
from core import security_core
from core.command_engine import ENGINE

# Bypass security for test
security_core.SECURITY.verify_manifest = lambda: (True, "OK")

app = QApplication(sys.argv)
win = MainWindow()

# Headless mock
win.show = lambda: None
win.live_terminal.show = lambda: None

def wait_for_engine():
    loop = QEventLoop()
    def check_state():
        if not ENGINE.process or ENGINE.process.state() == QProcess.NotRunning:
            loop.quit()
    timer = QTimer()
    timer.timeout.connect(check_state)
    timer.start(500)
    loop.exec()

print("\n=== STARTING LIVE FIRE TEST 2 ===")

tests = [
    "gpu cpu win cleaner.ps1",
    "Profile1.ps1",
    "Profile2.ps1",
    "win 10.ps1",
    "VALHALLA networkGaming Tweaks.ps1"
]

for test in tests:
    print(f"\n--- TESTING: {test} ---")
    win.run_script_from_ui(test)
    wait_for_engine()

print("\n--- FINAL TERMINAL OUTPUT ---")
print(win.live_terminal.output.toPlainText())
print("\n=== TEST COMPLETE ===")
app.quit()
