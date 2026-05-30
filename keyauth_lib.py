import requests
import json
import time
import hashlib
import os
import sys
import platform
import uuid
import subprocess

# ✅ DEBUG: Print loaded path
# print(f"✅ LOADED keyauth_lib FROM: {__file__}")

# ✅ TEST MODE - Set to True to simulate KeyAuth failure
TEST_KEYAUTH_FAIL = False

def get_hwid():
    """
    ✅ Get consistent HWID using MachineGuid from Windows Registry
    This is the same HWID used by security_guard.py for consistency
    """
    try:
        out = subprocess.check_output(
            ['reg', 'query', r'HKLM\SOFTWARE\Microsoft\Cryptography', '/v', 'MachineGuid'],
            text=True,
            stderr=subprocess.DEVNULL
        )
        # Extract the GUID value (last word)
        return out.strip().split()[-1]
    except Exception:
        return "UNKNOWN_HWID"

class api:
    def __init__(self, name, ownerid, secret, version, hash_to_check=""):
        self.name = name
        self.ownerid = ownerid
        self.secret = secret
        self.version = version
        self.hash_to_check = hash_to_check
        self.sessionid = ""
        self.enckey = ""
        self.initialized = False
        self.hwid = get_hwid()  # ✅ حفظ HWID عند الإنشاء

    def init(self):
        url = "https://keyauth.win/api/1.2/"
        post_data = {
            "type": "init",
            "ver": self.version,
            "name": self.name,
            "ownerid": self.ownerid,
            "secret": self.secret,
            "hash": self.hash_to_check,
        }

        r = requests.post(url, data=post_data, timeout=10)
        
        try:
            res = r.json()
        except Exception:
            raise Exception(f"KeyAuth init failed (non-JSON response): {r.text[:200]}")

        if not res.get("success"):
            raise Exception(res.get("message", "Init failed"))

        self.sessionid = res["sessionid"]
        self.enckey = res.get("enckey", "")
        self.initialized = True
        return True

    def license(self, key):
        if not self.initialized:
            self.init()

        url = "https://keyauth.win/api/1.2/"
        post_data = {
            "type": "license",
            "key": key,
            "sessionid": self.sessionid,
            "name": self.name,
            "ownerid": self.ownerid,
            "hwid": self.hwid,
        }

        r = requests.post(url, data=post_data)
        res = r.json()
        return res
    def login(self, username, password):
        if not self.initialized:
            self.init()

        url = "https://keyauth.win/api/1.2/"
        post_data = {
            "type": "login",
            "username": username,
            "pass": password,          # ✅ مهم
            "password": password,      # ✅ احتياطي
            "sessionid": self.sessionid,
            "name": self.name,
            "ownerid": self.ownerid,
            "hwid": self.hwid,
        }

        r = requests.post(url, data=post_data, timeout=10)
        res = r.json()
        
        print("LOGIN RES:", res)
        
        if res.get("success"):
            self.user_data = res
        else:
            raise Exception(res.get("message", "Login failed"))
        
        return res

    def register(self, username, password, license_key):
        if not self.initialized:
            self.init()

        url = "https://keyauth.win/api/1.2/"
        post_data = {
            "type": "register",
            "username": username,
            "pass": password,          # ✅ مهم
            "password": password,      # ✅ احتياطي
            "key": license_key,
            "sessionid": self.sessionid,
            "name": self.name,
            "ownerid": self.ownerid,
            "hwid": self.hwid,
        }

        r = requests.post(url, data=post_data, timeout=10)
        res = r.json()
        
        print("REGISTER RES:", res)
        
        if res.get("success"):
            self.user_data = res
        else:
            raise Exception(res.get("message", "Register failed"))
        
        return res

    def fetch_user_data(self):
        """Periodic check - validates user session with KeyAuth server"""
        global TEST_KEYAUTH_FAIL
        
        # ✅ TEST MODE: Simulate KeyAuth server failure
        if TEST_KEYAUTH_FAIL:
            raise Exception("TEST SERVER FAIL - KeyAuth server is down (simulated)")
        
        if not self.initialized:
            self.init()

        if not hasattr(self, 'user_data'):
            raise Exception("User data not available - not logged in")

        url = "https://keyauth.win/api/1.2/"
        post_data = {
            "type": "fetchuserdata",
            "sessionid": self.sessionid,
            "name": self.name,
            "ownerid": self.ownerid,
            "hwid": self.hwid,
        }
        
        print("DEBUG fetch_user_data post_data:", post_data)

        try:
            r = requests.post(url, data=post_data, timeout=10)
            res = r.json()

            if res.get("success"):
                self.user_data = res
                print("✅ User data fetched successfully")
                return res
            else:
                raise Exception(res.get("message", "Failed to fetch user data"))

        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during user data fetch: {e}")
