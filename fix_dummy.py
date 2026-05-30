import os

app_path = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA\main_app.py"
with open(app_path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace ValhallaScriptQueue with a dummy
old_queue = """class ValhallaScriptQueue(QObject):
    \"\"\"Queue-based script runner with sequential execution and output capture\"\"\"
    all_done = Signal()
    started_script = Signal(str)
    finished_script = Signal(str, int)

    def __init__(self, terminal: ValhallaTerminalWidget):
        super().__init__()
        self.term = terminal
        self.queue = []
        self.current = None

        self.proc = None  # GHOST KILLED
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyRead.connect(self._read_output)
        self.proc.finished.connect(self._on_finished)

        # ربط Input من التيرمنال
        self.term.input_entered.connect(self.send_input)
        # ربط Close من التيرمنال (اقفل الحالي وكمل)
        self.term.close_clicked.connect(self.stop_current_and_next)

    def start_queue(self, scripts: list):
        self.queue = [s for s in scripts if os.path.exists(s)]
        if not self.queue:
            self.all_done.emit()
            return
        
        self.term.clear_term()
        self.term.append("[VALHALLA SCRIPT QUEUE] STARTED\\n")
        self._run_next()

    def _run_next(self):
        if not self.queue:
            self.term.append("\\n[VALHALLA SCRIPT QUEUE] ALL TASKS COMPLETED\\n")
            self.all_done.emit()
            return

        self.current = self.queue.pop(0)
        self.term.append(f"\\n========== RUNNING {os.path.basename(self.current)} ==========\\n")
        self.started_script.emit(self.current)
        
        if self.current.lower().endswith('.bat') or self.current.lower().endswith('.cmd'):
            self.proc.start("cmd.exe", ["/c", self.current])
        elif self.current.lower().endswith('.ps1'):
            self.proc.start("powershell.exe", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", self.current])
        else:
            self.proc.start(self.current)

    def _read_output(self):
        data = self.proc.readAll().data().decode(errors='ignore')
        self.term.append(data)

    def _on_finished(self, exitCode, exitStatus):
        self.term.append(f"\\n[FINISHED] {os.path.basename(self.current)} exited with code {exitCode}\\n")
        self.finished_script.emit(self.current, exitCode)
        QTimer.singleShot(100, self._run_next)

    def send_input(self, txt: str):
        if self.proc.state() == QProcess.Running:
            self.proc.write((txt + "\\n").encode())

    def stop_current_and_next(self):
        if self.proc.state() != QProcess.NotRunning:
            self.term.append("\\n[⚠ STOP] Current script terminated by user\\n")
            self.proc.kill()
            self.proc.waitForFinished(2000)
        QTimer.singleShot(50, self._run_next)"""

new_queue = """class ValhallaScriptQueue(QObject):
    all_done = Signal()
    started_script = Signal(str)
    finished_script = Signal(str, int)

    def __init__(self, terminal):
        super().__init__()
        self.term = terminal
    
    def start_queue(self, scripts: list):
        self.all_done.emit()"""

content = content.replace(old_queue, new_queue)

with open(app_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Dummy class replaced successfully.")
