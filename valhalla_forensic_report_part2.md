# VALHALLA OPTMIzer - Forensic Blueprint (Part 2 of 2)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 6 — SCRIPTS ENGINE & BATCH LOGIC
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**The Core Execution Model:**
Instead of re-implementing Windows tweaking logic natively in Python via `winreg` or `ctypes`, the application almost exclusively acts as a GUI wrapper around standalone `.ps1`, `.bat`, and `.reg` files stored in the `scripts/` directory.

*   **PowerShell Execution:**
    Most complex logic resides in `.ps1` files (e.g., `GamingOptimizer.ps1`, `VALHALLA_Master_Optimizer.ps1`). The app calls these using `subprocess.Popen` or `QProcess` with the arguments:
    `powershell -NoProfile -NoExit -ExecutionPolicy Bypass -File <script.ps1>`
*   **Privilege Escalation:**
    Many scripts (like `VALHALLA_Master_Optimizer.ps1`) contain internal self-elevation checks at the top of the file:
    ```powershell
    if (-not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
        Exit
    }
    ```
    This forces a UAC prompt when the script runs if the main Python app isn't already elevated. `admin.manifest` exists in the root, indicating the developer intends the entire `.exe` to be run as Administrator via PyInstaller manifest injection.
*   **Registry Imports:**
    `.reg` files are executed silently via:
    `reg import <file.reg>`
*   **Output Parsing:**
    `QProcess` channels are merged (Stdout and Stderr combined) and read asynchronously via `readyReadStandardOutput`. Custom terminal dialogs (like `ToolTerminal`) parse strings like `[OK]`, `[INFO]`, `[WARN]` to apply syntax coloring.

**Hidden Risks/Weak Spots:**
-   Relying on external scripts exposes the raw tweaking logic. Anyone can extract the `scripts/` folder and use the tweaks for free without needing the KeyAuth licensed GUI.
-   `ExecutionPolicy Bypass` is necessary but inherently flags many endpoint protection/antivirus engines.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 7 — BUILD & PACKAGING WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

While there is no explicit `build.bat` present in the provided files, the architecture suggests a strict packaging routine:

1.  **Integrity Generation:** Before building, `build_manifest.py` is run locally to crawl the working directory, calculate SHA-256 hashes of all `.py`, `.json`, `.ps1`, `.bat`, and `.cmd` files, and save the result into `manifest.json`.
2.  **PyInstaller Compilation:** The app uses PyInstaller to bundle into a single `.exe`. The `admin.manifest` file is injected during this process to ensure the `.exe` requests Administrator privileges on launch (`<requestedExecutionLevel level="requireAdministrator" uiAccess="false"/>`).
3.  **Path Resolution (`sys._MEIPASS`):** Inside `main_app.py` and `security_guard.py`, logic exists to determine `BASE_DIR`. If `getattr(sys, 'frozen', False)` is true, it knows it's running from the PyInstaller extracted temp folder (`sys._MEIPASS`). Otherwise, it runs relative to `__file__`.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 8 — KEYAUTH & SESSION FORENSIC
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Authentication Flow:**
-   `keyauth_lib.py` initializes with specific Application ID, Owner ID, and Version from `keyauth_config.py`.
-   The library communicates over standard HTTPS to `https://keyauth.win/api/1.2/`.
-   Hardware identification is performed via `get_hwid()`, which reads `Computer\HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Cryptography\MachineGuid`.
-   Upon successful login (`api.login(username, password)`), KeyAuth returns a success response.

**Session State (`session.json`):**
-   The app saves the session data to `session.json` (Username, an empty string for the password, and a Unix timestamp).
-   *Critical Note:* `session.json` is stored in plaintext. While the password isn't written to disk, modifying the session file could potentially break or confuse the session re-validation logic.
-   The actual user password is saved to a global memory variable `login.RUNTIME_PASSWORD` to allow the periodic 2-minute timer in `main_app.py` to transparently re-authenticate the user without interrupting them.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 9 — CRITICAL BUGS & CODE SMELLS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1.  **Webhook Exposure (High Severity):**
    `security_guard.py` contains the Discord webhook URL in plaintext. This is trivial to reverse engineer. Malicious actors will spam this webhook or report it to Discord Trust & Safety, resulting in the webhook being deleted.
2.  **`os._exit(0)` Hard Kills (Medium Severity):**
    Using `os._exit(0)` instantly kills the interpreter. While effective for anti-tamper, if a script is halfway through modifying the registry or writing a file, this will cause partial writes and system corruption for the user.
3.  **Process Polling Latency (Medium Severity):**
    Polling `psutil.process_iter()` every 1 second inside `main_app.py` (`fast_guard_check`) creates a noticeable CPU overhead spike, which is antithetical to a gaming optimizer.
4.  **False Positive Security Flags (High Severity):**
    The `FORBIDDEN` process list includes legitimate Windows tools like `snippingtool.exe`, `gamebar.exe`, and `mspaint.exe`. Users legitimately trying to screenshot their game performance will be falsely flagged as reverse engineers and the app will crash.
5.  **Monolithic Architecture (Medium Severity):**
    `main_app.py` is nearly 9,000 lines long. UI logic, business logic, network requests, and external process management are entirely intertwined, making the codebase fragile and difficult to maintain.
6.  **QProcess Memory Leaks (Low Severity):**
    If a user closes a custom dialog (like `CleanerDialog`) while `QProcess` is still running, the process may orphan or the QProcess object may not be garbage collected properly depending on how the parent widget is destroyed.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 10 — ACTIONABLE V2 REBUILD ROADMAP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

To transition this from a monolithic, script-heavy application into a professional, enterprise-grade V2, the following roadmap is recommended:

**PHASE 1: Architectural Refactoring**
*   **Modularize UI:** Break `main_app.py` into separate components: `router.py`, `ui/tabs/cpu.py`, `ui/tabs/gpu.py`, etc. Use Qt Designer `.ui` files to separate view logic from business logic.
*   **Centralize Process Execution:** Create a single `CommandEngine` class that handles all subprocess execution, logging, and error handling asynchronously via `QThreadPool` or `asyncio`, eliminating redundant `QProcess` boilerplate in every dialog.

**PHASE 2: Security Modernization**
*   **Proxy the Webhook:** Never put a Discord webhook in client code. Create a lightweight serverless function (e.g., AWS Lambda, Cloudflare Worker) that accepts encrypted payloads from the client and forwards them to Discord. This hides the webhook URL.
*   **WMI Event Subscriptions:** Replace the 1-second `psutil` polling loop with a WMI Process Creation Event Subscription. The OS will notify your app when a new process starts, drastically reducing CPU usage.
*   **Graceful Degradation:** Instead of `os._exit(0)`, implement a lockdown state. If a violation is detected, cleanly abort running optimization scripts, display a warning UI, and then exit gracefully. Remove `snippingtool.exe` and `gamebar.exe` from the forbidden list.

**PHASE 3: Logic Internalization**
*   **Move away from `.ps1`/`.bat`:** Translating the raw PowerShell tweaking logic (registry edits, service stopping) into native Python using `winreg` and `psutil`. This prevents users from simply stealing the `scripts/` folder and completely obfuscates the core intellectual property within the compiled `.exe`.

**PHASE 4: UI / UX Upgrades**
*   **Offload Rendering:** Move the `StarField` animation off the CPU. Use `QOpenGLWidget` or replace it with a pre-rendered, lightweight video loop (WebM) to save CPU cycles.
*   **DPI Awareness:** Ensure the PySide6 app explicitly sets high-DPI scaling attributes (`QApplication.setHighDpiScaleFactorRoundingPolicy`) to prevent UI breaking on 4K monitors.

---
**END OF FORENSIC BLUEPRINT**
