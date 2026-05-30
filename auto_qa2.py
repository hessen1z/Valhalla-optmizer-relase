"""
VALHALLA TRUE MASS QA — Direct ENGINE Test
Tests 20 script keys through the unified ENGINE pipeline.
"""
import sys, os, time
sys.path.insert(0, r"d:\dev zone\projects\VALHALLA OPTMIzer\gui\VALHALLA")

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QProcess, QTimer

app = QApplication(sys.argv)

from core.command_engine import ENGINE
from core.script_registry import resolve_script, SCRIPTS, ALIASES

# ============ TEST DEFINITIONS ============
TESTS = [
    # SET A — Registry / Reg Tweaks
    ("CPU Boost",           "CPU Boost"),
    ("Kernel",              "Kernel"),
    ("Regy",                "Regy.reg"),
    ("DPC-ISR lat",         "DPC-ISR lat.reg"),
    # SET B — Standard PS1 Runners
    ("Gaming Optimizer",    "GamingOptimizer.ps1"),
    ("Win10 Optimize",      "Win10 Optimize.ps1"),
    ("Network Gaming",      "VALHALLA_Network_GUI.ps1"),
    ("Mega Cleaner",        "MegaCleaner.ps1"),
    ("Master Optimizer",    "VALHALLA Master Optimizer.ps1"),
    # SET C — CMD/BAT Family
    ("Checkup Full",        "checkup_full.bat"),
    ("DSCleaner",           "DSCleaner.bat"),
    ("NF Cleaner",          "NF Cleaner.bat"),
    ("Backup Restore",      "win backup-restor point cleaner.cmd"),
    # SET D — Interactive / Menu Scripts
    ("GPU CPU Win Cleaner", "gpu cpu win cleaner.ps1"),
    ("Super Optimize",      "super optmize.ps1"),
    ("Performance Dialog",  "GamingOptimizer.ps1"),
    # SET E — Dynamic Auto-Discovered / Profiles
    ("Profile1",            "Profile1"),
    ("Profile2",            "Profile2"),
    # SET F — RAM MENU
    ("Ram 8gb",             "8gb.reg"),
    ("Ram Custom",          "custom.reg"),
]

results = []
test_idx = 0

def run_test():
    global test_idx
    if test_idx >= len(TESTS):
        generate_report()
        return

    label, key = TESTS[test_idx]
    print(f"\n{'='*50}")
    print(f"[TEST {test_idx+1}/20] {label} -> key='{key}'")
    print(f"{'='*50}")

    # Step 1: Registry resolution
    try:
        normalized = ENGINE.normalize_key(key)
        path, final_key = resolve_script(normalized)
        registry_ok = True
        registry_miss = False
        resolved_path = path
        print(f"  [REGISTRY] OK -> {final_key} -> {path}")
    except Exception as e:
        registry_ok = False
        registry_miss = True
        resolved_path = None
        final_key = key
        print(f"  [REGISTRY MISS] {e}")
        results.append({
            "label": label,
            "key": key,
            "registry": False,
            "started": False,
            "output": "",
            "admin": False,
            "error": str(e),
            "status": "REGISTRY MISS"
        })
        test_idx += 1
        QTimer.singleShot(200, run_test)
        return

    # Step 2: File exists?
    file_exists = os.path.exists(resolved_path) if resolved_path else False
    print(f"  [FILE EXISTS] {file_exists}")
    if not file_exists:
        results.append({
            "label": label,
            "key": key,
            "registry": True,
            "started": False,
            "output": "",
            "admin": False,
            "error": f"File not found: {resolved_path}",
            "status": "FILE MISSING"
        })
        test_idx += 1
        QTimer.singleShot(200, run_test)
        return

    # Step 3: Try ENGINE.run (with 2s timeout then kill)
    captured_output = []
    engine_error = []
    started = False
    admin_warning = False

    def on_output(text):
        nonlocal admin_warning
        captured_output.append(text)
        if "[ADMIN PRIVILEGES MAY BE REQUIRED]" in text:
            admin_warning = True
        if "[ENGINE ERROR]" in text:
            engine_error.append(text)

    ENGINE.output.connect(on_output)

    try:
        ENGINE.run(key)
        started = True
        print(f"  [ENGINE] Started OK")
    except Exception as e:
        print(f"  [ENGINE ERROR] {e}")
        engine_error.append(str(e))

    # Wait 2 seconds, then kill & collect
    def collect():
        nonlocal started
        try:
            ENGINE.output.disconnect(on_output)
        except:
            pass

        # Kill if still running
        if ENGINE.process and ENGINE.process.state() != QProcess.NotRunning:
            ENGINE.process.kill()
            ENGINE.process.waitForFinished(1000)

        out_text = "".join(captured_output)
        status = "SUCCESS"
        if engine_error:
            status = "ENGINE ERROR"
        elif admin_warning:
            status = "ADMIN DENIED"
        elif not started:
            status = "FAILED TO START"

        print(f"  [RESULT] {status}")
        if admin_warning:
            print(f"  [ADMIN] ⚠️ Admin privileges may be required")
        if out_text.strip():
            preview = out_text.strip()[:200].replace('\n', ' | ')
            print(f"  [OUTPUT PREVIEW] {preview}")

        results.append({
            "label": label,
            "key": key,
            "registry": registry_ok,
            "started": started,
            "output": out_text[:500],
            "admin": admin_warning,
            "error": "; ".join(engine_error) if engine_error else "",
            "status": status
        })

        global test_idx
        test_idx += 1
        QTimer.singleShot(500, run_test)

    QTimer.singleShot(2000, collect)


def generate_report():
    print("\n\n" + "=" * 60)
    print("  VALHALLA TRUE MASS QA — FINAL REPORT")
    print("=" * 60)

    success = sum(1 for r in results if r["status"] == "SUCCESS")
    admin = sum(1 for r in results if r["status"] == "ADMIN DENIED")
    miss = sum(1 for r in results if r["status"] == "REGISTRY MISS")
    file_miss = sum(1 for r in results if r["status"] == "FILE MISSING")
    engine_err = sum(1 for r in results if r["status"] == "ENGINE ERROR")
    fail_start = sum(1 for r in results if r["status"] == "FAILED TO START")

    lines = []
    lines.append("=" * 60)
    lines.append("  VALHALLA TRUE MASS QA — FINAL REPORT")
    lines.append("=" * 60)
    lines.append("")

    set_names = {0: "SET A — Registry/Reg Tweaks", 4: "SET B — Standard PS1",
                 9: "SET C — CMD/BAT", 13: "SET D — Interactive",
                 16: "SET E — Profiles", 18: "SET F — RAM MENU"}

    for i, r in enumerate(results):
        if i in set_names:
            lines.append(f"\n--- {set_names[i]} ---")

        icon = "✅" if r["status"] == "SUCCESS" else "⚠️" if r["status"] == "ADMIN DENIED" else "❌"
        line = f"{icon} [{r['label']}] -> {r['status']}"
        if r["error"]:
            line += f"  ({r['error'][:80]})"
        lines.append(line)
        print(line)

    lines.append(f"\n{'='*40}")
    lines.append(f"SUCCESS:        {success}/20")
    lines.append(f"ADMIN DENIED:   {admin}/20")
    lines.append(f"REGISTRY MISS:  {miss}/20")
    lines.append(f"FILE MISSING:   {file_miss}/20")
    lines.append(f"ENGINE ERROR:   {engine_err}/20")
    lines.append(f"FAILED START:   {fail_start}/20")
    lines.append(f"{'='*40}")

    summary = "\n".join(lines)
    print(f"\n{summary}")

    with open("qa_report.txt", "w", encoding="utf-8") as f:
        f.write(summary)

    print("\n[SAVED] qa_report.txt")
    QTimer.singleShot(500, app.quit)


print("[VALHALLA QA] Starting in 1 second...")
print(f"[REGISTRY] {len(SCRIPTS)} scripts, {len(ALIASES)} aliases")
QTimer.singleShot(1000, run_test)
app.exec()
