#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔐 VALHALLA Manifest Builder - Development Tool Only
====================================================
⚠️  IMPORTANT: This tool is used ONLY to build manifest.json during development.
It should NEVER be run during normal application execution.

Purpose:
    - Generates SHA256 hashes for all tracked files
    - Creates manifest.json used for anti-tamper protection
    - Once built, ANY file change will trigger security alerts

Workflow:
    1. Edit your code
    2. Run: python build_manifest.py
    3. Commit changes
    4. Deploy application
    5. Application is now LOCKED - any modification = alert

Usage:
    python build_manifest.py

After running this:
    ❌ Do NOT modify any code files
    ❌ Do NOT add/delete files without rebuilding
    ✅ If you must change code, rebuild manifest again
"""

import os
import sys
import json
import io
from security_guard import list_files_recursive, build_manifest

# Fix UTF-8 output encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    manifest_path = os.path.join(base_dir, "manifest.json")
    
    print("\n" + "=" * 70)
    print("🔐 VALHALLA MANIFEST BUILDER (Development Tool)")
    print("=" * 70)
    print(f"📂 Base Directory: {base_dir}")
    print(f"📄 Output File: {manifest_path}\n")
    
    # List files to track
    file_list = list_files_recursive(
        base_dir=base_dir,
        allowed_ext={".py", ".ps1", ".bat", ".cmd", ".reg", ".json", ".ico", ".qss"},
        ignore_dirs={"__pycache__", ".git", ".venv", "venv", "dist", "build", "final temp", "login temp", "temp main"},
        ignore_files={
            "manifest.json",
            "session.json",
            "security_settings.json",
            "build_manifest.py",
            "fix_tools.py"
        }
    )
    
    if not file_list:
        print("❌ No files found to include in manifest!")
        return
    
    print(f"📋 Files to be hashed ({len(file_list)} total):\n")
    for i, f in enumerate(file_list[:15], 1):
        print(f"   {i:2d}. ✓ {f}")
    if len(file_list) > 15:
        print(f"   ... and {len(file_list) - 15} more files")
    
    print("\n🔨 Building manifest.json...\n")
    
    try:
        build_manifest(base_dir, file_list, manifest_path)
        
        # Verify
        if os.path.exists(manifest_path):
            with open(manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                file_count = len(data.get("files", {}))
            
            print(f"✅ SUCCESS: Manifest built successfully!")
            print(f"   📊 Total files hashed: {file_count}")
            print(f"   💾 Location: {manifest_path}")
            
        print("\n" + "=" * 70)
        print("⚠️  IMPORTANT REMINDERS:")
        print("=" * 70)
        print("✅ Application is now LOCKED to this code state")
        print("✅ Any file modification will trigger security alerts")
        print("✅ If you modify code, RUN THIS SCRIPT AGAIN")
        print("✅ Never commit code without updating manifest")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
