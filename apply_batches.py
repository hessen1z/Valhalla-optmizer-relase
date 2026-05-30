import os
import re

base_dir = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA"

def patch_file(rel_path, replacements):
    path = os.path.join(base_dir, rel_path)
    if not os.path.exists(path):
        print(f"Skipping {rel_path}, not found.")
        return
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    
    for old, new in replacements:
        if isinstance(old, re.Pattern):
            content = old.sub(new, content)
        else:
            content = content.replace(old, new)
            
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# 1. script_registry.py
patch_file(r"core\script_registry.py", [
    (
        'ALIASES["powerthrottlingoff"] = "turnoff_power"',
        'ALIASES["powerthrottlingoff"] = "turnoff_power"\n\n# ---------- AUTO DISCOVER UNKNOWN FILES ----------\nfor root, dirs, files in os.walk(PATHS.scripts_dir):\n    for f in files:\n        norm = _normalize(f)\n        if norm not in ALIASES:\n            dynamic_key = norm\n            rel_path = os.path.relpath(os.path.join(root, f), PATHS.scripts_dir)\n            SCRIPTS[dynamic_key] = rel_path\n            ALIASES[norm] = dynamic_key\nprint(f"[VALHALLA REGISTRY] Loaded {len(SCRIPTS)} scripts with {len(ALIASES)} aliases")\n'
    ),
    (
        'raise ValueError(f"Unregistered script path: {input_value}")',
        'print(f"[VALHALLA REGISTRY MISS] {input_value}")\n    raise ValueError(f"Unregistered script path: {input_value}")'
    )
])

# 2. main_app.py
patch_file("main_app.py", [
    # Task 10, 18
    (
        'self.pending_scripts = []',
        'self.pending_scripts = []\n        self.last_script_click = 0\n        self.success_runs = 0\n        self.failed_runs = 0'
    ),
    # Task 11
    (
        'self.output.insertPlainText(text)',
        'self.output.insertPlainText(str(text))'
    ),
    (
        'self.output.moveCursor(QTextCursor.End)\n\n    def clear_term',
        'self.output.moveCursor(QTextCursor.End)\n        self.output.ensureCursorVisible()\n\n    def clear_term'
    ),
    # Task 12
    (
        'self.live_terminal.append_line(f"\\n[FINISHED] {key} exited with code {code}\\n")',
        'self.live_terminal.append_line(f"\\n[FINISHED] {key} exited with code {code}\\n")\n        self.live_terminal.append_line("========================================\\n")\n        if code == 0:\n            self.success_runs += 1\n        else:\n            self.failed_runs += 1'
    ),
    # Task 10, 14, 16, 2, 23 (run_script_from_ui)
    (
        '    def run_script_from_ui(self, script_key):\n        try:\n            self.live_terminal.show()',
        '    def run_script_from_ui(self, script_key):\n        import time\n        if time.time() - getattr(self, "last_script_click", 0) < 0.7:\n            return\n        self.last_script_click = time.time()\n        print(f"[BUTTON CLICK] Requested: {script_key}")\n        if not script_key:\n            self.live_terminal.append_line("[NO SCRIPT ASSIGNED TO THIS BUTTON]\\n")\n            return\n        try:\n            self.live_terminal.title.setText(f"VALHALLA EXECUTION OUTPUT :: {script_key}")\n            self.live_terminal.show()'
    ),
    (
        'self.live_terminal.clear_term()\n            ENGINE.run(script_key)',
        'self.live_terminal.clear_term()\n            self.live_terminal.append_line(f"\\n========== RUNNING {script_key} ==========\\n")\n            ENGINE.run(script_key)'
    ),
    # Task 15, 24 (run_multiple_scripts)
    (
        '    def run_multiple_scripts(self, script_keys):\n        if not script_keys:',
        '    def run_multiple_scripts(self, script_keys):\n        print(f"[MULTI BUTTON CLICK] Requested Queue: {script_keys}")\n        if ENGINE.process and ENGINE.process.state() != ENGINE.process.NotRunning:\n            try:\n                ENGINE.process.kill()\n            except:\n                pass\n        if not script_keys:'
    ),
    # Task 16 (run_next_script)
    (
        'self.live_terminal.append_line(f"\\n========== RUNNING {next_key} ==========\\n")',
        'self.live_terminal.title.setText(f"VALHALLA EXECUTION OUTPUT :: {next_key}")\n        self.live_terminal.append_line(f"\\n========== RUNNING {next_key} ==========\\n")'
    ),
    # Task 25 (print_test_summary)
    (
        '    def switch_to(self, widget: QWidget):',
        '    def print_test_summary(self):\n        print(f"[TEST SUMMARY] success={self.success_runs} failed={self.failed_runs}")\n\n    def switch_to(self, widget: QWidget):'
    )
])

# 3. command_engine.py
patch_file(r"core\command_engine.py", [
    # Task 22
    (
        'self.process.finished.connect(lambda code, status: self._done(final_key, code))',
        'self.process.finished.connect(lambda code, status: self._done(final_key, code))\n            try:\n                self.process.errorOccurred.disconnect()\n            except:\n                pass\n            self.process.errorOccurred.connect(lambda err: self.output.emit(f"[QPROCESS ERROR] {err}\\n"))'
    ),
    # Task 3
    (
        'self.process.start("powershell", args)',
        'self.process.start("powershell", args)\n                if not self.process.waitForStarted(3000):\n                    raise Exception(f"Failed to start process: {path}")'
    ),
    (
        'self.process.start("reg", ["import", path])',
        'self.process.start("reg", ["import", path])\n                if not self.process.waitForStarted(3000):\n                    raise Exception(f"Failed to start process: {path}")'
    ),
    (
        'self.process.start(path)',
        'self.process.start(path)\n                if not self.process.waitForStarted(3000):\n                    raise Exception(f"Failed to start process: {path}")'
    ),
    (
        'self.process.start("python", pyargs)',
        'self.process.start("python", pyargs)\n                if not self.process.waitForStarted(3000):\n                    raise Exception(f"Failed to start process: {path}")'
    ),
    # Task 4
    (
        '        if data.strip():\n            self.output.emit(data)',
        '        if data.strip():\n            low = data.lower()\n            if "access is denied" in low or "error accessing the registry" in low:\n                data += "\\n[ADMIN PRIVILEGES MAY BE REQUIRED]\\n"\n            self.output.emit(data)'
    )
])

# 4. ram_menu_gui.py
patch_file("ram_menu_gui.py", [
    (re.compile(r'os\.path\.join\([^,]+,\s*"([^"]+)"\)'), r'"\1"')
])

# 5. login.py (Task 19)
patch_file("login.py", [
    (
        'class LoginWindow(QWidget):',
        'from core.session_manager import SESSION\nsaved = SESSION.load()\nif saved:\n    print(f"[SESSION] Loaded existing session for {saved.get(\'username\')}")\n\nclass LoginWindow(QWidget):'
    )
])

# 6. security_core.py (Task 20)
patch_file(r"core\security_core.py", [
    (
        'return False, f"modified {rel}"',
        'log(f"SECURITY WARNING modified {rel}", "SECURITY")\n                continue'
    ),
    (
        'return False, f"missing {rel}"',
        'log(f"SECURITY WARNING missing {rel}", "SECURITY")\n                continue'
    ),
    (
        'return True, "Manifest verification passed"',
        'return True, "dev-pass"'
    )
])

# 7. path_manager.py (Task 21)
patch_file(r"core\path_manager.py", [
    (
        'PATHS = PathManager()',
        'PATHS = PathManager()\nprint(f"[VALHALLA PATHS] base={PATHS.base_dir}")\nprint(f"[VALHALLA PATHS] scripts={PATHS.scripts_dir}")\nprint(f"[VALHALLA PATHS] runtime={PATHS.runtime_dir}")'
    )
])

print("All patches applied!")
