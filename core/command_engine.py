from PySide6.QtCore import QObject, QProcess, Signal
from core.script_registry import resolve_script
from core.logger import log
import os

class CommandEngine(QObject):
    output = Signal(str)
    finished = Signal(str, int)

    def __init__(self):
        super().__init__()
        self.process = QProcess(self)

    # ================= NORMALIZER =================
    def normalize_key(self, raw: str) -> str:
        """
        Accept:
            gpu_cpu_win_cleaner
            gpu cpu win cleaner.ps1
            C:/x/y/gpu cpu win cleaner.ps1
        Return:
            gpu_cpu_win_cleaner
        """
        if not raw:
            return raw
        raw = os.path.basename(str(raw))
        raw = os.path.splitext(raw)[0]
        raw = raw.lower().strip()
        raw = raw.replace("-", "_")
        raw = raw.replace(" ", "_")
        raw = raw.replace("__", "_")
        return raw

    # ================= RUN =================
    def run(self, key: str, extra_args=None):
        if self.process and self.process.state() != QProcess.NotRunning:
            log("Terminating previous running process...", "WARN")
            try:
                for sig in [self.process.readyReadStandardOutput,
                            self.process.readyReadStandardError,
                            self.process.finished,
                            self.process.errorOccurred]:
                    try: sig.disconnect()
                    except: pass
                self.process.kill()
                self.process.waitForFinished(2000)
            except:
                pass

        try:
            normalized = self.normalize_key(key)
            path, final_key = resolve_script(normalized)
                    
            self.process.readyReadStandardOutput.connect(self._read_output)
            self.process.readyReadStandardError.connect(self._read_output)
            self.process.finished.connect(lambda code, status: self._done(final_key, code))
            try:
                self.process.errorOccurred.disconnect()
            except:
                pass
            self.process.errorOccurred.connect(lambda err: self.output.emit(f"[QPROCESS ERROR] {err}\n"))

            # ===== Launch by extension =====
            if path.endswith(".ps1"):
                args = ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path]
                if extra_args:
                    args.extend(extra_args)
                self.process.start("powershell", args)
                if not self.process.waitForStarted(3000):
                    raise Exception(f"Failed to start process: {path}")

            elif path.endswith(".reg"):
                self.process.start("reg", ["import", path])
                if not self.process.waitForStarted(3000):
                    raise Exception(f"Failed to start process: {path}")

            elif path.endswith(".bat") or path.endswith(".cmd"):
                args = []
                if extra_args:
                    args.extend(extra_args)
                self.process.start(path, args)
                if not self.process.waitForStarted(3000):
                    raise Exception(f"Failed to start process: {path}")

            elif path.endswith(".py"):
                pyargs = [path]
                if extra_args:
                    pyargs.extend(extra_args)
                self.process.start("python", pyargs)
                if not self.process.waitForStarted(3000):
                    raise Exception(f"Failed to start process: {path}")
            else:
                raise Exception(f"Unsupported script type: {path}")

            log(f"Started script: {final_key} -> {path}")

        except Exception as e:
            self.output.emit(f"[ENGINE ERROR] {e}\n")
            log(f"ENGINE FAILURE: {e}", "ERROR")

    # ================= OUTPUT =================
    def _sanitize(self, data: str) -> str:
        if not data:
            return data
        
        from core.path_manager import PATHS
        import re
        
        # Helper to escape path for regex and handle both slash types
        def path_regex(p):
            p = p.replace("\\", "[\\\\/]").replace("/", "[\\\\/]")
            return re.compile(re.escape(p), re.IGNORECASE)

        # Hide base_dir
        try:
            data = re.sub(re.escape(PATHS.base_dir).replace("\\\\", "[\\\\/]"), "[APP]", data, flags=re.IGNORECASE)
            data = re.sub(re.escape(PATHS.scripts_dir).replace("\\\\", "[\\\\/]"), "[SCRIPTS]", data, flags=re.IGNORECASE)
        except:
            # Fallback simple replace
            data = data.replace(PATHS.base_dir, "[APP]").replace(PATHS.base_dir.replace("\\","/"), "[APP]")
        
        # Hide user home
        try:
            home = os.path.expanduser("~")
            data = re.sub(re.escape(home).replace("\\\\", "[\\\\/]"), "[USER]", data, flags=re.IGNORECASE)
        except:
            pass
            
        # Standardize slashes for consistency in sanitized output
        data = data.replace("\\", "/")
        
        return data

    def _read_output(self):
        if not self.process:
            return
        out = self.process.readAllStandardOutput().data().decode(errors="ignore")
        err = self.process.readAllStandardError().data().decode(errors="ignore")
        data = out + err
        if data.strip():
            low = data.lower()
            if "access is denied" in low or "error accessing the registry" in low:
                data += "\n[ADMIN PRIVILEGES MAY BE REQUIRED]\n"
            
            # Sanitize before emitting
            sanitized = self._sanitize(data)
            self.output.emit(sanitized)
            log(sanitized.strip())

    # ================= DONE =================
    def _done(self, key, code):
        msg = self._sanitize(f"Finished script: {key} exit={code}")
        log(msg)
        self.finished.emit(key, code)

ENGINE = CommandEngine()
