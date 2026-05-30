import os
import json
import hashlib
from core.path_manager import PATHS
from core.logger import log

class SecurityCore:
    def sha256(self, path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()

    def verify_manifest(self):
        if not os.path.exists(PATHS.manifest_path):
            return False, "manifest missing"

        with open(PATHS.manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        files = data.get("files", {})
        for rel, expected in files.items():
            full = os.path.join(PATHS.base_dir, rel)
            if not os.path.exists(full):
                return False, f"missing {rel}"
            current = self.sha256(full)
            if current.lower() != expected.lower():
                return False, f"modified {rel}"

        return True, "ok"

    def graceful_violation(self, reason):
        log(f"SECURITY VIOLATION: {reason}", "SECURITY")
        return False

SECURITY = SecurityCore()
