import re

app_path = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA\main_app.py"
with open(app_path, "r", encoding="utf-8") as f:
    content = f.read()

# Fix A6 (PowerShellGuiTerminal)
# Replace start() completely using regex
a6_pattern = r'    def start\(self\):.*?        self\.process\.start\(cmd\[0\], cmd\[1:\]\)'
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
content = re.sub(a6_pattern, a6_new, content, flags=re.DOTALL)

# Fix A8 (SuperOptimizeDialog)
# Remove self.proc = QProcess(self)
content = content.replace("self.proc = QProcess(self)\n        self.proc.readyReadStandardOutput.connect(self.on_output)\n        self.proc.readyReadStandardError.connect(self.on_output)", "self.proc = None # GHOST KILLED")

with open(app_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Killed remaining parts of A6 and A8!")
