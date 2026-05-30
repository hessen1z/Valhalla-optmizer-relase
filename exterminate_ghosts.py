import os
import re

base_dir = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA"
app_path = os.path.join(base_dir, "main_app.py")
ram_path = os.path.join(base_dir, "ram_menu_gui.py")

with open(ram_path, "r", encoding="utf-8") as f:
    ram_content = f.read()

# G1
ram_replacement = """    # ================= RUN SCRIPT (QPROCESS - Inside GUI) =================
    def run_script(self, name):
        from core.command_engine import ENGINE
        from core.logger import log
        try:
            ENGINE.run(name)
        except Exception as e:
            log(f"RAM MENU run_script failed: {e}", "ERROR")

    # ================= ACTIONS ================="""
ram_content = re.sub(r'    # ================= RUN SCRIPT \(QPROCESS - Inside GUI\) =================.*?    # ================= ACTIONS =================', ram_replacement, ram_content, flags=re.DOTALL)

with open(ram_path, "w", encoding="utf-8") as f:
    f.write(ram_content)

with open(app_path, "r", encoding="utf-8") as f:
    app_content = f.read()

# G2
app_content = re.sub(r'# ======================= CHECKUP DIALOG =======================\nclass CheckupDialog\(QDialog\):.*?\n\n# ======================= WINDOWS OPTIMIZE PAGE =======================', '# ======================= WINDOWS OPTIMIZE PAGE =======================', app_content, flags=re.DOTALL)
app_content = app_content.replace(
    '        script_path = "checkup_full.bat"\n        dlg = CheckupDialog(script_path, self)\n        dlg.exec()',
    '        self.run_requested.emit("checkup_full.bat")'
)

# G3
wsval_old = """    def run_wsval(self):
        base_dir = BASE_DIR
        script = os.path.join(base_dir, "scripts", "wsval_tweaks.ps1")

        subprocess.Popen([
            "powershell",
            "-NoExit",
            "-ExecutionPolicy", "Bypass",
            "-File", script
        ])"""
wsval_new = """    def run_wsval(self):
        self.run_requested.emit("wsval_tweaks.ps1")"""
app_content = app_content.replace(wsval_old, wsval_new)

# G4
net_old = """    def run_network(self, mode):
        \"\"\"Run VALHALLA Network tweak with specified mode\"\"\"
        self.console.clear()
        self.console.append("[VALHALLA] Network tweak started...\\n")
        self.loader.start()

        base_dir = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(base_dir, "scripts", "VALHALLA_Network_GUI.ps1")

        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyRead.connect(self._on_network_output)
        self.proc.finished.connect(self._on_network_finished)

        self.proc.start(
            "powershell.exe",
            [
                "-NoProfile",
                "-NoExit",
                "-ExecutionPolicy", "Bypass",
                "-File", script,
                mode
            ]
        )"""
net_new = """    def run_network(self, mode):
        self.console.clear()
        self.console.append("[VALHALLA] Network tweak started...\\n")
        self.loader.start()
        from core.command_engine import ENGINE
        try:
            ENGINE.run("VALHALLA_Network_GUI.ps1", extra_args=[mode])
        except Exception as e:
            from core.logger import log
            log(f"run_network error: {e}", "ERROR")"""
app_content = app_content.replace(net_old, net_new)

# G5
cleaner_start_old = """    def on_start(self):
        \"\"\"Start cleaning process - open scripts in ToolTerminal popups\"\"\"
        # Get all checkboxes
        checkboxes = [self.cb_temp, self.cb_shader, self.cb_delivery, self.cb_update, self.cb_ram, self.cb_nfa]
        
        checked_scripts = []
        
        for checkbox in checkboxes:
            if checkbox.isChecked():
                label_text = checkbox.text()
                script_name = CLEANER_SCRIPTS.get(label_text)
                
                if script_name:
                    script_path = os.path.join(self.scripts_dir, script_name)
                    checked_scripts.append(script_path)
        
        if not checked_scripts:
            return
        
        # Run each script in ToolTerminal
        self.set_busy(True)
        self.drain_animation()
        
        for script_path in checked_scripts:
            run_cleaner_script(script_path)
        
        self.set_busy(False)"""
cleaner_start_new = """    def on_start(self):
        \"\"\"Start cleaning process - queue scripts in main engine\"\"\"
        checkboxes = [self.cb_temp, self.cb_shader, self.cb_delivery, self.cb_update, self.cb_ram, self.cb_nfa]
        checked_scripts = []
        for checkbox in checkboxes:
            if checkbox.isChecked():
                label_text = checkbox.text()
                script_name = CLEANER_SCRIPTS.get(label_text)
                if script_name:
                    checked_scripts.append(script_name)
        
        if not checked_scripts:
            return
        
        self.set_busy(True)
        self.drain_animation()
        
        # Route directly to the main app's queue
        main_win = self.window()
        if hasattr(main_win, "run_multiple_scripts"):
            main_win.run_multiple_scripts(checked_scripts)
            
        self.set_busy(False)"""
app_content = app_content.replace(cleaner_start_old, cleaner_start_new)

# Now manually disable ValhallaScriptQueue QProcess logic just in case it's used elsewhere
app_content = app_content.replace("self.proc = QProcess()", "self.proc = None  # GHOST KILLED")

with open(app_path, "w", encoding="utf-8") as f:
    f.write(app_content)

print("Exterminated Phase A ghosts!")
