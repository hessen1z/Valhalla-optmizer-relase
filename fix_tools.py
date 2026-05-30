#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix script to update main_app.py with new download system"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_APP = os.path.join(BASE_DIR, "main_app.py")

with open(MAIN_APP, "r", encoding="utf-8") as f:
    content = f.read()

# Replace first install_tool (around line 352)
old_install_1 = '''    def install_tool(self, key):
        from PySide6.QtWidgets import QFileDialog
        import os

        tool = TOOLS_DOWNLOADS.get(key)
        if not tool:
            QMessageBox.information(self, "Info", "Tool not configured")
            return

        file_id = tool.get("file_id")
        if not file_id:
            QMessageBox.information(self, "Info", "Tool download not available")
            return

        suggested = tool.get("file", "download.bin")
        save_path, _ = QFileDialog.getSaveFileName(self, "Save file as", suggested)
        if not save_path:
            return

        try:
            download_from_gdrive(file_id, save_path)
        except Exception as e:
            QMessageBox.critical(self, "Download Error", str(e))
            return

        if not os.path.exists(save_path) or os.path.getsize(save_path) < 1024 * 100:
            QMessageBox.critical(self, "Error", "Downloaded file is invalid or too small")
            return

        try:
            os.startfile(save_path)
        except Exception as e:
            QMessageBox.critical(self, "Launch Error", str(e))'''

new_install = '''    def install_tool(self, key):
        import os
        import webbrowser
        from PySide6.QtWidgets import QMessageBox

        tool = TOOLS_DOWNLOADS.get(key)
        if not tool:
            QMessageBox.information(self, "Info", "Tool not configured")
            return

        if tool.get("type") == "browser":
            webbrowser.open(tool.get("url"))
            return

        desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop", "VALHALLA")
        os.makedirs(desktop_dir, exist_ok=True)

        save_path = os.path.join(desktop_dir, tool.get("file", "download.bin"))

        try:
            download_file(tool.get("url"), save_path)
        except Exception as e:
            QMessageBox.critical(self, "Download Error", str(e))
            return

        QMessageBox.information(
            self,
            "Downloaded",
            f"{tool.get('name')} downloaded successfully.\\n\\nLocation: {save_path}"
        )

        try:
            os.startfile(save_path)
        except Exception as e:
            QMessageBox.critical(self, "Launch Error", str(e))'''

if old_install_1 in content:
    content = content.replace(old_install_1, new_install, 1)
    print("✅ Replaced first install_tool")
else:
    print("❌ First install_tool not found")

# Replace second install_tool (around line 7245)
old_install_2 = '''    def install_tool(self, key):
        # Backwards-compatible installer: open embedded Drive view if available
        tool = TOOLS_DOWNLOADS.get(key)
        if not tool:
            QMessageBox.information(self, "Not available", f"{key} is not available yet.")
            return

        link = tool.get("drive_link")
        filename = tool.get("file")
        if not link:
            QMessageBox.information(self, "Not available", f"{tool.get('name','Tool')} is not available yet.")
            return

        if not filename:
            QMessageBox.information(self, "Not available", f"{tool.get('name','Tool')} has no expected filename configured.")
            return

        # remember expected filename for auto-detect
        self.expected_filename = filename

        # Open embedded webview for Google Drive (non-blocking)
        try:
            self.open_drive_embedded(link)
        except Exception:
            # Fallback to external browser
            import webbrowser
            webbrowser.open(link)

        # start polling Downloads folder
        self.start_auto_detect()'''

new_install_2 = '''    def install_tool(self, key):
        import os
        import webbrowser
        from PySide6.QtWidgets import QMessageBox

        tool = TOOLS_DOWNLOADS.get(key)
        if not tool:
            QMessageBox.information(self, "Info", "Tool not configured")
            return

        if tool.get("type") == "browser":
            webbrowser.open(tool.get("url"))
            return

        desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop", "VALHALLA")
        os.makedirs(desktop_dir, exist_ok=True)

        save_path = os.path.join(desktop_dir, tool.get("file", "download.bin"))

        try:
            download_file(tool.get("url"), save_path)
        except Exception as e:
            QMessageBox.critical(self, "Download Error", str(e))
            return

        QMessageBox.information(
            self,
            "Downloaded",
            f"{tool.get('name')} downloaded successfully.\\n\\nLocation: {save_path}"
        )

        try:
            os.startfile(save_path)
        except Exception as e:
            QMessageBox.critical(self, "Launch Error", str(e))'''

if old_install_2 in content:
    content = content.replace(old_install_2, new_install_2, 1)
    print("✅ Replaced second install_tool")
else:
    print("❌ Second install_tool not found")

# Write back
with open(MAIN_APP, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ All replacements done!")
