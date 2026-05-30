import os
import re

app_path = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA\main_app.py"
with open(app_path, "r", encoding="utf-8") as f:
    content = f.read()

# GHOST A6: PowerShellGuiTerminal
a6_old = """    def start(self):
        self.console.clear()
        self.console.append(f"[VALHALLA GUI TERMINAL] Executing: {os.path.basename(self.script_path)}\\n")

        # Choose execution command based on file extension
        if self.script_path.endswith(".ps1"):
            cmd = [
                "powershell",
                "-NoLogo",
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-File", self.script_path
            ]
        elif self.script_path.endswith((".bat", ".cmd")):
            cmd = ["cmd", "/c", self.script_path]

        elif self.script_path.endswith(".reg"):
            cmd = ["reg", "import", self.script_path]

        else:
            self.console.append("❌ Unknown file type")
            return

        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.MergedChannels)

        # ✅ important so we can write to stdin
        self.process.setInputChannelMode(QProcess.ManagedInputChannel)

        # apply env vars if any
        if self._env_vars:
            env = self.process.processEnvironment()
            for k, v in self._env_vars.items():
                env.insert(k, v)
            self.process.setProcessEnvironment(env)

        # connect signals
        try:
            self.process.readyReadStandardOutput.connect(self._on_output)
        except Exception:
            # fallback for platforms or PySide versions
            self.process.readyRead.connect(self._on_output)

        self.process.finished.connect(self._on_finish)

        # start
        self.process.start(cmd[0], cmd[1:])"""
a6_new = """    def start(self):
        self.console.clear()
        self.console.append(f"[VALHALLA GUI TERMINAL] Executing: {os.path.basename(self.script_path)}\\n")
        self.process = None # GHOST KILLED
        from core.command_engine import ENGINE
        try:
            ENGINE.run(self.script_path)
            self.console.append(f"✅ Dispatched to main ENGINE.\\n")
        except Exception as e:
            self.console.append(f"❌ Error dispatching to ENGINE: {e}\\n")"""
if a6_old in content:
    content = content.replace(a6_old, a6_new)

# A6 send_input
a6_input_old = """    def send_input(self):
        text = self.input.text().strip()
        if not text:
            return

        self.console.append(f"> {text}")

        # ensure we have a running process
        if getattr(self, "process", None) and self.process.state() == QProcess.Running:
            self.process.write((text + "\\n").encode())
            
        self.input.clear()"""
a6_input_new = """    def send_input(self):
        text = self.input.text().strip()
        if not text:
            return
        self.console.append(f"> {text}")
        if getattr(self, "process", None) and self.process.state() == QProcess.Running:
            self.process.write((text + "\\n").encode())
        self.input.clear()"""
if a6_input_old in content:
    content = content.replace(a6_input_old, a6_input_new)

# GHOST A7: PerformanceDialog
a7_old = """    def run_option(self, option):
        self.console.clear()
        self.console.append(f"[VALHALLA] Running option {option}...\\n")

        base_dir = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(base_dir, "scripts", "GamingOptimizer.ps1")

        self.proc.start(
            "powershell.exe",
            [
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-File", script,
                option
            ]
        )"""
a7_new = """    def run_option(self, option):
        self.console.clear()
        self.console.append(f"[VALHALLA] Running option {option}...\\n")
        from core.command_engine import ENGINE
        try:
            ENGINE.run("GamingOptimizer.ps1", extra_args=[option])
            self.console.append("✅ Sent to Main Engine.\\n")
        except Exception as e:
            self.console.append(f"❌ Error: {e}\\n")"""
if a7_old in content:
    content = content.replace(a7_old, a7_new)
content = content.replace("self.proc = QProcess(self)\n        self.proc.setProcessChannelMode(QProcess.MergedChannels)", "self.proc = None # GHOST KILLED")

# GHOST A8: SuperOptimizeDialog
a8_old = """    def run_option(self, opt):
        script = os.path.join(
            BASE_DIR,
            "scripts",
            "super optmize.ps1"
        )

        self.console.append("\\n▶ Launching Super Optimize Tool ...\\n")

        self.proc.start(
            "powershell",
            [
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-File", script
            ]
        )"""
a8_new = """    def run_option(self, opt):
        self.console.append("\\n▶ Launching Super Optimize Tool ...\\n")
        from core.command_engine import ENGINE
        try:
            ENGINE.run("super optmize.ps1")
        except Exception as e:
            self.console.append(f"❌ Error: {e}\\n")"""
if a8_old in content:
    content = content.replace(a8_old, a8_new)

# A8 guard
a8_input_old = """    def send_input(self):
        if not self.proc or self.proc.state() != QProcess.Running:
            self.console.append("⚠️ Process not running.")
            return"""
a8_input_new = """    def send_input(self):
        if getattr(self, "proc", None) is None or self.proc.state() != QProcess.Running:
            self.console.append("⚠️ Process not running locally.")
            return"""
content = content.replace(a8_input_old, a8_input_new)

a8_enter_old = """    def send_enter(self):
        if self.proc.state() != QProcess.Running:
            self.console.append("\\n⚠ Process not running.")
            return"""
a8_enter_new = """    def send_enter(self):
        if getattr(self, "proc", None) is None or self.proc.state() != QProcess.Running:
            self.console.append("\\n⚠ Process not running locally.")
            return"""
content = content.replace(a8_enter_old, a8_enter_new)

with open(app_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Final Ghosts Eliminated!")
