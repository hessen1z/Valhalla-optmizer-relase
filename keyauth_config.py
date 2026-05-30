import sys, os, hashlib, base64
from keyauth_lib import api

def _d(v):
    return base64.b64decode(v).decode()

# ✅ Plain Text
_NAME = "VALHALLA OPTMIZER"
_OWNER = "dXRzv81ohL"

# ✅ Base64 Encrypted
_SECRET = _d(base64.b64encode("72eaede1b4cf2384532c062f5d4bff4e1c69ca25becc0887e2a9aeb9be9dceee".encode()).decode())

def getchecksum():
    exe = sys.argv[0]
    if not os.path.isfile(exe):
        return ""
    with open(exe, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

keyauthapp = api(
    name=_NAME,
    ownerid=_OWNER,
    secret=_SECRET,
    version="1.0",
    hash_to_check=getchecksum()
)
