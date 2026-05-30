import os
import sys
from pathlib import Path

class PathManager:
    def __init__(self):
        self.base_dir = self._get_base_dir()
        self.runtime_dir = self._get_runtime_dir()
        self.assets_dir = self._resolve("assets")
        self.scripts_dir = self._resolve("scripts")
        self.manifest_path = self._resolve("manifest.json")
        self.session_path = os.path.join(self.runtime_dir, "session.json")
        self.security_settings = self._resolve("security_settings.json")

    def _get_base_dir(self):
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__ + "/.."))

    def _get_runtime_dir(self):
        root = os.path.join(os.getenv("APPDATA"), "VALHALLA")
        os.makedirs(root, exist_ok=True)
        return root

    def _resolve(self, relative):
        if getattr(sys, 'frozen', False):
            return os.path.join(sys._MEIPASS, relative)
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", relative)

PATHS = PathManager()
