import os
import time
from core.path_manager import PATHS

LOG_FILE = os.path.join(PATHS.runtime_dir, "valhalla.log")

def log(message: str, level: str = "INFO"):
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] [{level}] {message}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception as e:
        print(f"[LOGGER ERROR] Could not write to log file: {e}")
