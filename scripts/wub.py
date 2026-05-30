import os
import sys
import urllib.request

# Replace this with the actual direct download URL for Windows Update Blocker
DOWNLOAD_URL = "https://www.sordum.org/downloads/?st=wub"  # not a direct file URL
FILENAME = "Wub.exe"

def main():
    desktop = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")
    if not os.path.exists(desktop):
        print("Desktop not found")
        return
    save_path = os.path.join(desktop, FILENAME)
    try:
        print(f"Downloading {DOWNLOAD_URL} -> {save_path}")
        urllib.request.urlretrieve(DOWNLOAD_URL, save_path)
        print("Done. Saved to Desktop:", save_path)
    except Exception as e:
        print("Download failed:", e)

if __name__ == '__main__':
    main()
