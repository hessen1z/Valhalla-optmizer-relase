import os

base_dir = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA"
files_to_check = [f for f in os.listdir(base_dir) if f.endswith('.py')]

patterns = ["QProcess", "startDetached", "subprocess.Popen", "os.startfile", "os.system"]

for f in files_to_check:
    if f in ["tool_terminal.py", "test_gui_2.py", "test_gui.py", "apply_batches.py", "mass_replace.py"]: continue
    if f == "command_engine.py": continue
    
    path = os.path.join(base_dir, f)
    with open(path, "r", encoding="utf-8") as file:
        try:
            lines = file.readlines()
        except:
            continue
            
        for i, line in enumerate(lines):
            for p in patterns:
                if p in line:
                    if p == "QProcess" and not ("self.proc" in line or "self.process" in line):
                        continue
                    if "import " in line or "def " in line:
                        continue
                    
                    print(f"\n=== {f} : Line {i+1} [{p}] ===")
                    start = max(0, i - 1)
                    end = min(len(lines), i + 10)
                    for j in range(start, end):
                        print(f"{j+1}: {lines[j].rstrip()}")
                    break
