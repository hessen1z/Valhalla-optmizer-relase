# VALHALLA OPTMIzer - Forensic Blueprint (Part 1 of 2)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 1 — GLOBAL PROJECT PURPOSE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**What type of software it is:**
VALHALLA OPTMIzer is a premium, monetized Windows PC optimization, debloat, and game-boosting utility. It uses a custom-built, highly stylized dark-themed GUI (via PySide6) and relies heavily on running embedded PowerShell, batch, and registry scripts to apply system-level changes. It is heavily protected by anti-tampering, anti-capture, and anti-debugging mechanisms to protect its intellectual property and enforce its KeyAuth-based commercial licensing.

**All Main Modules:**
1.  **Authentication & Licensing (`login.py`, `keyauth_lib.py`, `keyauth_config.py`):** Handles user registration, login, and hardware-locked (HWID) license verification via the external KeyAuth service.
2.  **Core Application & GUI (`main_app.py`, `ram_menu_gui.py`, `tool_terminal.py`):** The primary interface. It acts as a router to trigger various system scripts, download external tools, and apply tweaks.
3.  **Security & Integrity (`security_guard.py`, `build_manifest.py`):** A robust security layer that runs continuously to block screenshots, detect reverse-engineering tools, verify file integrity via a SHA-256 manifest, and report violations to a Discord webhook.
4.  **Execution Engine (`tool_terminal.py`, QProcess wrappers):** The sub-system responsible for running `.ps1`, `.bat`, and `.reg` scripts in the background or interactively while capturing standard output/error to display in the UI.

**Full Execution Flow:**
1.  **Startup:** The user executes `login.py` (or the compiled `.exe` pointing to `login.py`). `main_app.py` has a hard block preventing direct execution.
2.  **Pre-Flight Security:** `login.py` immediately calls `_verify_on_startup()` (checking file hashes against `manifest.json`) and scans for forbidden processes (e.g., Cheat Engine, Wireshark, Snipping Tool).
3.  **Authentication:** User enters credentials and license key. `keyauth_lib.py` validates this against the KeyAuth API.
4.  **Session Creation:** Upon success, user data is saved to `session.json`, and the password is saved *in-memory only* to `main_app.py.RUNTIME_PASSWORD`.
5.  **Main UI Handoff:** The login window fades out, and `MainWindow` from `main_app.py` is instantiated and fades in.
6.  **Continuous Enforcement:** `MainWindow` starts a periodic timer (every 2 mins) checking `session.json` integrity, KeyAuth license validity, and `manifest.json` integrity. `security_guard.py` continuously enforces `SetWindowDisplayAffinity` (anti-capture) and polls for forbidden processes.
7.  **Termination:** Closing the main window kills the application. Any security violation triggers a Discord webhook report (with a screen grab if permitted) followed by a `hard_kill()` (os._exit(0)).

**File Communication:**
Files are highly interdependent. `login.py` dynamically imports `main_app.py`. Both import `security_guard.py`, which validates if it was called internally via `_mark_called_from_app()`. State is passed via the filesystem (`session.json`, `security_settings.json`) and via global variables (`RUNTIME_PASSWORD`).

**What the User Sees:**
A heavily stylized, frameless window with a "StarField" animated background, glowing borders, and modern typography. Menus are side-navigated, showing custom tools, game-specific optimizations (e.g., "Where Winds Meet"), and terminal-like outputs when applying tweaks.

**What Background Systems Run Hidden:**
-   `CaptureProtectionMonitor`: Checks every 5 seconds if the window is still un-capturable.
-   Forbidden Process Scanner: Scans `psutil` process list for debuggers/recorders.
-   KeyAuth heartbeat / License re-validation.
-   QThread/QProcess handlers capturing stdout from invisible PowerShell instances.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 2 — FILE BY FILE DEEP AUTOPSY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

### 1. `login.py`
**Purpose:** Entry point of the application. Handles authentication, initial security checks, and UI transition to the main app.
**Classes:**
-   `Toast`: Custom animated notification UI.
-   `MainCard`: Base UI container.
-   `StarField`: Animated background widget drawing moving stars and a glowing border.
-   `LoginWindow`: Main window managing the login/register state machine and UI elements.
**Key Functions:** `_verify_on_startup`, `auth_flow`, `enforce_version`, `login_clicked`, `fade_to_main_gui`.
**Responsibilities:** Bootstrapping security, validating KeyAuth, writing `session.json`, and handing off execution to `main_app.py`.
**Imports:** PySide6, `keyauth_config`, `security_guard`.
**Called By:** User execution (EntryPoint).
**Dependencies:** KeyAuth API, `manifest.json`, `security_guard.py`.
**Hidden Risks/Weak Spots:**
-   Stores KeyAuth user info in `session.json` in plaintext.
-   Imports `main_app` dynamically inside `login_clicked`, which can cause slight UI stutter.
-   Drag-to-move implementation on `LoginWindow` overrides standard OS window management, potentially causing clipping issues on multi-monitor setups.
**Unfinished:** `local_ver = "1.0"` is hardcoded in `enforce_version`.
**Modernization:** Use a proper state-management system instead of passing strings to `Toast`. Move background animations to a dedicated worker thread or use OpenGL/QML to prevent main thread blocking.

### 2. `main_app.py`
**Purpose:** The colossal core routing hub and main user interface.
**Classes:**
-   `ScriptRunner (QThread)`: Non-blocking script executor.
-   `MainWindow (QMainWindow)`: The massive main interface containing all sub-pages.
-   `ClickableCard`, `CmdConsole`, `ThinLoadingBar`: Custom UI components.
-   `InteractiveProcessMixin`: Mixin for running processes.
-   Dialogs: `CleanerDialog`, `VRRDialog`, `NetworkGamingDialog`, `HDDOptimizeDialog`, `SSDOptimizeDialog`, `PowerShellGuiTerminal`, `PerformanceDialog`, `SuperOptimizeDialog`.
**Key Functions:** `check_app_version`, `periodic_recheck`, `install_from_assets`, `start_direct_download`, `handle_install`.
**Responsibilities:** Rendering all main tabs, downloading external tools (NVIDIA app, DDU, etc.), executing optimization scripts via QProcess, and enforcing the 2-minute security heartbeat.
**Imports:** PySide6, `requests`, `security_guard`, `tool_terminal`, etc.
**Called By:** `login.py` upon successful authentication.
**Dependencies:** `scripts/` folder, `assets/` folder, `session.json`.
**Hidden Risks/Weak Spots:**
-   **Massive File Size:** At 8,900+ lines, it is a monolithic god-object. Unmaintainable.
-   **QProcess Leaks:** Many dialogs instantiate `QProcess` but lack robust cleanup if the user forces closes the dialog while a script is running (though `tool_terminal` attempts this).
-   **UI Freezes:** `download_file` uses `requests.get` synchronously inside some direct tool installers, which will freeze the PySide6 UI thread.
**Unfinished:** Hardcoded `local_ver = "1.0"`. `open_game_settings` explicitly states "Any other game is coming soon".
**Modernization:** Break this file into multiple modules (e.g., `ui_components.py`, `download_manager.py`, `page_router.py`). Move all `requests.get` calls to `QRunnable`/`QThreadPool` or `asyncio`.

### 3. `security_guard.py`
**Purpose:** The anti-tamper, anti-crack, and reporting engine.
**Classes:**
-   `CaptureProtectionManager`: Wraps `SetWindowDisplayAffinity`.
-   `CaptureProtectionMonitor`: Periodically re-applies affinity.
**Key Functions:** `_require_internal`, `enable_exclude_from_capture`, `detect_forbidden_process`, `discord_alert`, `send_violation_report`, `FULL_SECURITY_VIOLATION`, `build_manifest`, `verify_manifest`.
**Responsibilities:** Blocking screenshots, killing the app if debuggers/recorders are found, hashing files to prevent tampering, and sending Discord webhooks with user IPs/HWIDs.
**Imports:** `ctypes`, `psutil`, `requests`, `hashlib`, `PIL.ImageGrab`.
**Called By:** `login.py`, `main_app.py`.
**Dependencies:** Windows API (`user32.dll`), `manifest.json`.
**Hidden Risks/Weak Spots:**
-   `psutil.process_iter` is slow and CPU intensive. Running it every 1 second (`fast_guard_check` in main_app) degrades the very gaming performance the app is trying to boost.
-   Discord webhook is hardcoded in plaintext. A reverse engineer can easily extract it and spam the webhook to rate-limit or delete it.
-   `get_windows_hwid` relies on `MachineGuid`, which is easily spoofable via registry edits.
**Modernization:** Obfuscate or encrypt the webhook URL. Move process detection to a lower-level C++ DLL or use WMI event subscriptions instead of active polling.

### 4. `keyauth_lib.py` & `keyauth_config.py`
**Purpose:** Wrapper for the KeyAuth API and configuration parameters.
**Classes:** `api`
**Key Functions:** `init`, `login`, `register`, `license`, `fetch_user_data`, `getchecksum`.
**Responsibilities:** Communicating with `keyauth.win` to validate users.
**Imports:** `requests`, `base64`, `hashlib`.
**Called By:** `login.py`, `main_app.py`.
**Dependencies:** Internet connection, KeyAuth servers.
**Hidden Risks/Weak Spots:**
-   Standard Python requests to a known API. An attacker can use Fiddler/Wireshark (if they bypass the forbidden process list) to redirect `keyauth.win` to a local emulator, bypassing authentication entirely.
-   `getchecksum` in `keyauth_config.py` hashes `sys.argv[0]`. This is easily bypassed if the script is run indirectly.
**Modernization:** Implement request signing or SSL pinning. Consider using the official compiled KeyAuth C++ library via C-types for stronger protection against MITM attacks.

### 5. `tool_terminal.py`
**Purpose:** A reusable UI component to run external scripts and show their output in a terminal-like window.
**Classes:** `ToolTerminal (QDialog)`
**Key Functions:** `run_process`, `read_output`, `send_input`, `analyze_output_line`.
**Responsibilities:** Executing `.ps1`, `.bat`, `.reg`, capturing output, and parsing lines to color-code Success/Warning/Error messages.
**Imports:** PySide6, `subprocess`.
**Called By:** `main_app.py`.
**Dependencies:** Target scripts.
**Hidden Risks/Weak Spots:**
-   `analyze_output_line` relies on string matching (e.g., looking for "[OK]" or "Error"). If a script outputs a different format, the analyzer fails.
-   It uses `QProcess.MergedChannels`, mixing stdout and stderr, making it hard to distinguish true errors from informational warnings.
**Modernization:** Standardize script outputs (e.g., force scripts to output JSON status objects) and parse them structuredly rather than regex/string matching.

### 6. `ram_menu_gui.py`
**Purpose:** A dedicated dialog for RAM and System tweaks (Restore Points, Win32 Priority).
**Classes:** `RamMenuGUI (QDialog)`
**Key Functions:** `run_script`, `restore`, `backup`, `win32`.
**Responsibilities:** Providing a specific UI for a subset of scripts.
**Imports:** PySide6.
**Called By:** `main_app.py`.
**Dependencies:** specific scripts in `scripts/`.
**Hidden Risks/Weak Spots:** Redundant logic. It re-implements `QProcess` execution and output capturing that already exists in `tool_terminal.py` and `main_app.py`.
**Modernization:** Deprecate this file and route its functions through `ToolTerminal` or `InteractiveProcessMixin`.

### 7. `build_manifest.py` & `manifest.json`
**Purpose:** Developer tool to hash all files and the resulting hash map.
**Key Functions:** `main`, `list_files_recursive`.
**Responsibilities:** Scanning the directory, generating SHA-256 hashes, and writing to `manifest.json` to lock the build state.
**Hidden Risks:** If a developer forgets to run this before packaging, the app will auto-kill itself on user machines immediately upon launch.

### 8. `fix_tools.py`
**Purpose:** A temporary regex/replace script used during development to patch `main_app.py` with a new download system.
**Hidden Risks:** Should not be included in production builds. Dead code meant for a specific refactor phase.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 3 — FULL EXECUTION MAP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **OS Execution:** User launches `login.exe` (compiled `login.py`).
2. **Import Phase:** `login.py` imports PySide6, `keyauth_config`, and `security_guard`.
3. **Security Init:** `security_guard.py` evaluates `_mark_called_from_app()`.
4. **Manifest Check:** `login.py` calls `_verify_on_startup()`. Reads `manifest.json`, hashes all live `.py`, `.bat`, `.ps1` files. Kills process if mismatch.
5. **Environment Check:** `detect_forbidden_process()` scans `psutil`. Kills and Webhooks if `wireshark.exe` or `x64dbg.exe` is found.
6. **GUI Init:** `QApplication` starts. `LoginWindow` is drawn.
7. **Authentication:** User clicks "Sign In". `auth_flow()` contacts KeyAuth.
8. **Session Save:** On success, `session.json` is written. `main_app.RUNTIME_PASSWORD` is injected in memory.
9. **Transition:** `LoginWindow` triggers `fade_to_main_gui()`. `main_app.MainWindow` is instantiated.
10. **Protection Lock:** `MainWindow` constructor calls `_apply_capture_protection()` invoking `SetWindowDisplayAffinity`.
11. **Heartbeat Start:** `MainWindow` starts two timers:
    - 2-minute timer: Verifies KeyAuth license validity, `session.json` integrity, and manifest integrity.
    - 1-second timer (`fast_guard_check`): Scans for forbidden processes.
    - 10-second timer (`_reapply_capture_protection`): Re-applies window affinity in case an external tool stripped it.
12. **User Interaction:** User clicks "Gaming Optimizer". `MainWindow` spawns a `QProcess` (e.g., via `ToolTerminal`), running `scripts/GamingOptimizer.ps1`.
13. **Teardown:** User closes the app. `QProcess` instances are killed. Application exits.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 4 — SECURITY SYSTEM FORENSIC REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**`security_guard.py` Deep Dive:**

*   **Anti-Screenshot / Capture (`CaptureProtectionManager`):**
    *   **Method:** Uses `ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, 0x11)`.
    *   **Effect:** The OS composite manager black-boxes the window for all capture APIs (PrintScreen, OBS, Discord stream).
    *   **Weakness:** Only protects the application window. Does not protect console windows spawned externally. Can be bypassed by a kernel-mode driver stripping the flag from the window object.
*   **Anti-Debug / Anti-Process Monitor:**
    *   **Method 1:** `ctypes.windll.kernel32.IsDebuggerPresent()`.
    *   **Method 2:** Active polling of `psutil.process_iter()` against a hardcoded set `FORBIDDEN` containing 30+ tools (e.g., `x64dbg.exe`, `cheatengine.exe`, `processhacker.exe`).
    *   **Weakness:** Name-based blacklisting is trivial to bypass. A cracker simply renames `cheatengine.exe` to `chrome.exe`.
*   **Manifest Verification:**
    *   **Method:** Custom SHA-256 hashing of all files listed in `manifest.json`.
    *   **Weakness:** The verification logic is inside Python. A cracker can unpack the `.exe`, modify `security_guard.py` to always return `True, "OK"`, and repack it.
*   **Discord Webhook Reporting:**
    *   **Method:** Sends a JSON payload via `requests.post` to a hardcoded URL.
    *   **Data Exfiltrated:** Username, HWID, Hostname, Public IP (via ipify.org), Windows User, OS version, Reason for violation.
    *   **Screenshot Evidence:** If `allow_violation_screenshot` is true, temporarily drops window affinity, grabs a screenshot via `PIL.ImageGrab`, attaches it to the webhook, restores affinity, and deletes the temp file.
    *   **Weakness:** High risk of false flags if a user is legitimately running a tool like `snipandsketch.exe` in the background. The hardcoded webhook is a massive vulnerability; malicious actors can extract it and spam it to termination.
*   **Hard Kill:**
    *   **Method:** `os._exit(0)` ensuring immediate, ungraceful termination bypassing any Python exception handlers or `finally` blocks.
*   **False Flags:**
    *   `snippingtool.exe`, `mspaint.exe`, `gamebar.exe`, `xbox.exe` are in the forbidden list. If a user has Xbox Game Bar running in the background (which is default in Windows 11), the app will crash and flag them as a cracker. This is a severe UX flaw.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
## SECTION 5 — GUI ARCHITECTURE REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Framework:** PySide6 (Qt for Python).
**Styling Paradigm:** Highly customized, hardcoded CSS strings injected via `setStyleSheet`.
**Structure:**
-   **Frameless Design:** `Qt.FramelessWindowHint` and `Qt.WA_TranslucentBackground` are used everywhere. Custom mouse tracking (`mousePressEvent`, `mouseMoveEvent`) is implemented to allow dragging.
-   **Main Layout:** A `QStackedWidget` (`self.pages`) acts as a router holding different sub-pages (`cpu_page`, `gpu_page`, etc.).
-   **Side Menu:** A vertical layout of `QPushButton` widgets acting as navigation tabs. They use custom `:checked` states to highlight the active tab.
-   **Animations:** `QPropertyAnimation` is used for fade-ins/fade-outs (modifying `QGraphicsOpacityEffect`) and geometric movements (like the `Toast` notification sliding in).
-   **StarField Background:** A highly complex `QWidget` overriding `paintEvent`. It tracks 170 virtual "stars" with varying speeds and opacities, recalculating their positions every 16ms via a `QTimer`. It also calculates a moving glowing border using a `QPainterPath` and `pointAtPercent`.
**Weaknesses:**
-   **Performance:** Redrawing 170 stars and complex gradient paths via CPU rasterization (QPainter) every 16ms is extremely inefficient and will increase idle CPU usage, ironically counteracting the app's purpose as an optimizer.
-   **Maintainability:** CSS is scattered across thousands of lines. Changing a primary color requires hundreds of find-and-replace operations.
-   **DPI Scaling:** Frameless windows with hardcoded pixel sizes (e.g., `self.setFixedSize(900, 520)`) often break on 4K or high-DPI monitors, leading to clipped text and misaligned elements.
