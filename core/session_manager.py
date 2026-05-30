import os
import json
import time
from core.path_manager import PATHS

class SessionManager:
    def save(self, username, keyauth_blob=None):
        data = {
            "username": username,
            "created": int(time.time()),
            "keyauth": keyauth_blob or {}
        }
        with open(PATHS.session_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self):
        try:
            with open(PATHS.session_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return None

    def clear(self):
        try:
            os.remove(PATHS.session_path)
        except:
            pass

SESSION = SessionManager()
