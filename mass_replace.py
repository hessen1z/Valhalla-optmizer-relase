import re

file_path = r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA\main_app.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# BATCH A
content = re.sub(
    r'self\.run_requested\.emit\(\s*os\.path\.join\([^,]+,\s*"([^"]+)"\)\s*\)',
    r'self.run_requested.emit("\1")',
    content
)

# BATCH B
content = re.sub(
    r'self\.run_script_from_ui\(\s*os\.path\.join\([^,]+,\s*"([^"]+)"\)\s*\)',
    r'self.run_script_from_ui("\1")',
    content
)

# BATCH C
content = re.sub(
    r'os\.path\.join\((self\.scripts_dir|SCRIPTS_DIR|PATHS\.scripts_dir),\s*"([^"]+)"\)',
    r'"\2"',
    content
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Mass replacement complete!")
