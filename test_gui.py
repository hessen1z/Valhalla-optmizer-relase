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

print("=== STARTING LIVE FIRE TEST ===")

# Test 1: REG (cpu_boost)
print("\n--- TEST 1: REG (cpu_boost) ---")
win.run_script_from_ui("cpu_boost")
wait_for_engine()
print("Terminal Output:")
print(win.live_terminal.output.toPlainText())

# Test 2: PS1 (checkup_fix)
print("\n--- TEST 2: BAT (checkup_fix) ---")
win.run_script_from_ui("checkup_fix")
wait_for_engine()
print("Terminal Output:")
print(win.live_terminal.output.toPlainText())

# Test 3: CMD (ram_custom)
print("\n--- TEST 3: CMD (ram_custom) ---")
win.run_script_from_ui("ram_custom")
wait_for_engine()
print("Terminal Output:")
print(win.live_terminal.output.toPlainText())

# Test 4: Queue
print("\n--- TEST 4: QUEUE (cpu_boost, ram_16gb) ---")
win.run_multiple_scripts(["cpu_boost", "ram_16gb"])
while getattr(win, "multi_queue", []):
    wait_for_engine()
wait_for_engine()
print("Terminal Output:")
print(win.live_terminal.output.toPlainText())

print("\n=== TEST COMPLETE ===")
app.quit()
