"""
============================================================
   RAFIN-TxT Free Fire Account Generator
   ────────────────────────────────────────
   Author   : RAFIN-TxT
   Version  : 4.0.0
   Hosted   : Vercel (vercel.app)
   Features : Custom Nickname · OB56 · Regional IP
              Device Profile · GetLoginData
============================================================
"""

# ──────────────────────────────────────────────────────────
#  IMPORTS
# ──────────────────────────────────────────────────────────
from flask import Flask, request, jsonify

import os
import re
import time
import json
import uuid
import hmac
import socket
import random
import hashlib
import threading

import requests
import httpx
import urllib3

from concurrent.futures import ThreadPoolExecutor, as_completed
from Crypto.Cipher  import AES
from Crypto.Util.Padding import pad


# ──────────────────────────────────────────────────────────
#  NETWORK SETUP (IPv4 force)
# ──────────────────────────────────────────────────────────
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass


# ──────────────────────────────────────────────────────────
#  APP INIT
# ──────────────────────────────────────────────────────────
app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

AUTHOR  = "RAFIN-TxT"
VERSION = "4.0.0"


# ──────────────────────────────────────────────────────────
#  CRYPTO / CONSTANTS
# ──────────────────────────────────────────────────────────
AES_KEY = b"4>!?DMF*4U+:T$.4"
AES_IV  = b"tru1*eN!tIC.b}j~"

CLIENT_SECRET  = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
API_SECRET_KEY = CLIENT_SECRET
APP_ID         = 100067

GAME_VERSION       = "1.135.3"
GAME_VERSION_CODE  = "2019121489"
DEFAULT_RELEASE    = "OB56"
UNITY_VERSION      = "2018.4.12f1"


# ──────────────────────────────────────────────────────────
#  API ENDPOINTS
# ──────────────────────────────────────────────────────────
OAUTH_REGISTER_URL = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
OAUTH_TOKEN_URL    = "https://100067.connect.garena.com/oauth/guest/token/grant"
MAJOR_REGISTER_URL = "https://loginbp.ppmainecoonghj.com/MajorRegister"
MAJOR_LOGIN_URL    = "https://loginbp.ppmainecoonghj.com/MajorLogin"
CHOOSE_REGION_URL  = "https://loginbp.ppmainecoonghj.com/ChooseRegion"
CHOOSE_NEWBIE_URL  = "https://loginbp.ppmainecoonghj.com/ChooseNewbieChoice"
GETLOGIN_IND_URL   = "https://clientbp.freefireind.in/GetLoginData"


# ──────────────────────────────────────────────────────────
#  REGION / LANGUAGE MAP
# ──────────────────────────────────────────────────────────
REGION_LANG = {
    "BD":  "bn", "IND": "hi", "PK":  "ur", "SG":  "en", "ID":  "id",
    "ME":  "ar", "CIS": "ru", "TH":  "th", "EU":  "en", "US":  "en",
    "SAC": "es", "LK":  "en", "VN":  "vi", "BR":  "pt", "NA":  "en",
}

VALID_REGIONS = set(REGION_LANG.keys())


# ──────────────────────────────────────────────────────────
#  XOR KEY / STATIC BLOBS
# ──────────────────────────────────────────────────────────
XOR_KEY = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30, 0x30, 0x30, 0x30, 0x30,
    0x32, 0x30, 0x31, 0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

FIELD_22 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
    "e94b8177f6b089"
)

FIELD_102 = bytes.fromhex(
    "4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162"
)


# ──────────────────────────────────────────────────────────
#  REGIONAL IP POOLS
# ──────────────────────────────────────────────────────────
REGIONAL_IPS = {
    "BD":  ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME":  ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG":  ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID":  ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK":  ["110.37.224.15", "182.185.120.25"],
    "US":  ["104.28.12.10", "172.67.180.20"],
    "BR":  ["177.54.144.10", "189.45.120.20"],
    "EU":  ["185.220.100.10", "51.15.120.30"],
    "TH":  ["103.86.50.10", "171.96.120.20"],
    "CIS": ["95.165.120.10", "188.170.80.20"],
    "SAC": ["190.104.120.10", "200.45.80.20"],
    "LK":  ["112.134.120.10", "123.231.80.20"],
    "VN":  ["113.160.120.10", "171.244.80.20"],
    "NA":  ["104.28.12.10", "172.67.180.20"],
}


# ──────────────────────────────────────────────────────────
#  DEVICE PROFILE / USER AGENTS
# ──────────────────────────────────────────────────────────
DEVICES = [
    ("samsung SM-E135F",
     "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
     "Mali-G52",
     "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8"),
]

USER_AGENTS = [
    "GarenaMSDK/4.0.44(samsung SM-E135F;Android 14;bn;BD;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(Samsung SM-E135F;Android 14;en;BD;app 1.135.3 2019121489;)",
]

REAL_CLIENT_PROFILE = {
    8:   "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
    9:   "Handheld",
    10:  "airtel",
    12:  1672,
    13:  750,
    14:  "338",
    15:  "ARMv7 VFPv3 NEON | 2002 | 8",
    16:  3702,
    17:  "Mali-G52",
    18:  "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
    24:  "Handheld",
    25:  "samsung SM-E135F",
    41:  "airtel",
    57:  "7428b253defc164018c604a1ebbfebdf",
    60:  52037,
    61:  5355,
    62:  3723,
    63:  3,
    64:  5483,
    65:  52037,
    66:  5483,
    67:  52037,
    74:  "/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64",
    77:  "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk",
    94:  "KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG",
    96:  '{"cur_rate":null,"support_etc2":false}',
    104: 53792,
    105: 1,
    106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
    107: "1.d730388340c30660",
    108: FIELD_22,
}


# ──────────────────────────────────────────────────────────
#  GLOBAL STATE / CACHE
# ──────────────────────────────────────────────────────────
_VERCFG_SIGN_CACHE = {
    "IND": "1.763c4ba554933976",
    "BD":  "1.d730388340c30660",
    "SG":  "1.f03abb0051baf3c6",
}
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"

_VERSION_CONFIG_CACHE = {}

_REG_LOCK          = threading.Lock()
_LAST_REG_AT       = 0.0
_REG_MIN_GAP       = 1.6
_REG_COOLDOWN_UNTIL = 0.0


# ──────────────────────────────────────────────────────────
#  PROTOBUF HELPERS
# ──────────────────────────────────────────────────────────
def write_varint(value):
    result = []
    while value > 127:
        result.append((value & 0x7F) | 0x80)
        value >>= 7
    result.append(value)
    return bytes(result)


def write_varint_field(field_num, value):
    return write_varint((field_num << 3) | 0) + write_varint(value)


def write_string_field(field_num, value):
    b = value.encode("utf-8")
    return write_varint((field_num << 3) | 2) + write_varint(len(b)) + b


def write_bytes_field(field_num, value):
    return write_varint((field_num << 3) | 2) + write_varint(len(value)) + value


def assemble_proto(fields):
    data = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None:
            continue
        if isinstance(value, bool):
            data.extend(write_varint_field(fn, int(value)))
        elif isinstance(value, int):
            data.extend(write_varint_field(fn, value))
        elif isinstance(value, str):
            data.extend(write_string_field(fn, value))
        elif isinstance(value, (bytes, bytearray)):
            data.extend(write_bytes_field(fn, bytes(value)))
        elif isinstance(value, dict):
            sub = assemble_proto(value)
            data.extend(write_bytes_field(fn, sub))
    return bytes(data)


def read_varint(data, offset):
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def parse_proto(data):
    result = {}
    offset = 0
    while offset < len(data):
        tag, offset = read_varint(data, offset)
        if tag is None:
            break
        fn = tag >> 3
        wt = tag & 0x7
        if wt == 0:
            val, offset = read_varint(data, offset)
            result[fn] = val
        elif wt == 2:
            length, offset = read_varint(data, offset)
            if length is None or offset + length > len(data):
                break
            raw = data[offset:offset + length]
            offset += length
            try:
                result[fn] = raw.decode("utf-8")
            except Exception:
                result[fn] = raw
        elif wt == 1:
            if offset + 8 > len(data):
                break
            offset += 8
        elif wt == 5:
            if offset + 4 > len(data):
                break
            offset += 4
        else:
            break
    return result


# ──────────────────────────────────────────────────────────
#  CRYPTO HELPERS
# ──────────────────────────────────────────────────────────
def aes_encrypt(plain):
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(plain, AES.block_size))


def xor_open_id(open_id):
    b = open_id.encode("utf-8")
    return bytes(x ^ XOR_KEY[i % len(XOR_KEY)] for i, x in enumerate(b))


def generate_signature(payload):
    body = json.dumps(payload, separators=(",", ":"))
    return hmac.new(API_SECRET_KEY.encode(), body.encode(), hashlib.sha256).hexdigest()


# ──────────────────────────────────────────────────────────
#  VERSION CONFIG
# ──────────────────────────────────────────────────────────
def fetch_version_config(region="BD", session=None):
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE:
        return _VERSION_CONFIG_CACHE[reg]

    app_version = "1.135.1"
    s   = session or requests.Session()
    pkg = "com.garena.game.ffi" if reg == "IND" else "com.dts.freefireth"

    try:
        ps = s.get(
            f"https://play.google.com/store/apps/details?id={pkg}&hl=en&gl=US",
            headers={"User-Agent": "Mozilla/5.0"}, timeout=3, verify=False,
        )
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 135, 1):
                    app_version = best
    except Exception:
        pass

    lang = REGION_LANG.get(reg, "en")
    url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )

    res = (DEFAULT_RELEASE, GAME_VERSION,
           "https://loginbp.ppmainecoonghj.com/",
           "https://ffmconnect.ppmainecoonghj.com", app_version)

    try:
        r = s.get(url, timeout=5, verify=False)
        if r.status_code == 200:
            j = r.json()
            server_url     = j.get("server_url") or "https://loginbp.ppmainecoonghj.com/"
            remote_version = j.get("remote_version") or GAME_VERSION
            latest_release = j.get("latest_release_version") or DEFAULT_RELEASE
            gops           = [u.strip() for u in j.get("gop_url", "").split(";") if u.strip()]
            gop_1          = gops[0] if gops else "https://ffmconnect.ppmainecoonghj.com"
            if j.get("vercfg_sign") and reg not in _VERCFG_SIGN_CACHE:
                _VERCFG_SIGN_CACHE[reg] = str(j["vercfg_sign"])
            res = (latest_release, remote_version, server_url, gop_1, app_version)
    except Exception:
        pass

    _VERSION_CONFIG_CACHE[reg] = res
    return res


# ──────────────────────────────────────────────────────────
#  STEP 1 · GUEST REGISTER
# ──────────────────────────────────────────────────────────
def register_guest(session, password):
    payload = {"app_id": APP_ID, "client_type": 2, "password": password, "source": 2}
    body    = json.dumps(payload, separators=(",", ":"))
    sig     = generate_signature(payload)

    global _LAST_REG_AT, _REG_COOLDOWN_UNTIL

    for attempt in range(3):
        with _REG_LOCK:
            now = time.time()
            wait_until = max(_LAST_REG_AT + _REG_MIN_GAP + random.uniform(0.1, 0.5),
                             _REG_COOLDOWN_UNTIL)
            if wait_until > now:
                time.sleep(wait_until - now)
            _LAST_REG_AT = time.time()

        headers = {
            "Host":             "100067.connect.garena.com",
            "Accept":           "application/json",
            "Accept-Encoding":  "gzip",
            "Connection":       "Keep-Alive",
            "Content-Type":     "application/json; charset=utf-8",
            "User-Agent":       random.choice(USER_AGENTS),
            "Authorization":    f"Signature {sig}",
        }

        try:
            resp = session.post(OAUTH_REGISTER_URL, headers=headers, data=body,
                                verify=False, timeout=10)
            if resp.status_code == 200:
                rj  = resp.json()
                uid = rj.get("data", {}).get("uid") or rj.get("uid")
                if uid:
                    return str(uid)
                raise Exception(f"register missing uid: {str(rj)[:120]}")

            if resp.status_code == 429 or "too_many_requests" in resp.text:
                ra = resp.headers.get("Retry-After")
                try:
                    wait_s = max(6.0, min(60.0, float(ra))) if ra else min(22.0, 6.0 * (attempt + 1))
                except Exception:
                    wait_s = 8.0 * (attempt + 1)
                with _REG_LOCK:
                    _REG_COOLDOWN_UNTIL = max(_REG_COOLDOWN_UNTIL, time.time() + wait_s)
                time.sleep(wait_s)
                continue

            raise Exception(f"Register HTTP {resp.status_code}: {resp.text[:120]}")

        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(0.5 * (attempt + 1))


# ──────────────────────────────────────────────────────────
#  STEP 2 · TOKEN GRANT
# ──────────────────────────────────────────────────────────
def get_token(session, uid, password):
    data = {
        "uid":           str(uid),
        "password":      password,
        "response_type": "token",
        "client_type":   "2",
        "client_secret": CLIENT_SECRET,
        "client_id":     str(APP_ID),
    }
    headers = {
        "Host":             "100067.connect.garena.com",
        "User-Agent":       random.choice(USER_AGENTS),
        "Content-Type":     "application/x-www-form-urlencoded",
        "Accept-Encoding":  "gzip, deflate",
        "Connection":       "Keep-Alive",
    }

    for attempt in range(3):
        try:
            resp = session.post(OAUTH_TOKEN_URL, headers=headers, data=data,
                                verify=False, timeout=15)
            if resp.status_code == 200:
                rj           = resp.json()
                access_token = rj.get("access_token")
                open_id      = rj.get("open_id")
                if access_token and open_id:
                    return access_token, open_id
                raise Exception(f"token grant bad body: {str(rj)[:120]}")

            if resp.status_code == 429:
                time.sleep(3.0 * (attempt + 1))
                continue

            raise Exception(f"Token HTTP {resp.status_code}: {resp.text[:120]}")

        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(0.3 * (attempt + 1))


# ──────────────────────────────────────────────────────────
#  STEP 3 · MAJOR REGISTER
# ──────────────────────────────────────────────────────────
def send_major_register(session, name, access_token, open_id,
                        lang="en", release_version=DEFAULT_RELEASE):
    field14 = xor_open_id(open_id)
    fields = {
        1:  name,
        2:  access_token,
        3:  open_id,
        5:  102000007,
        6:  4,
        7:  1,
        13: 1,
        14: field14,
        15: lang,
        16: 2,
        20: GAME_VERSION,
        21: 1,
        22: FIELD_22,
    }

    encrypted = aes_encrypt(assemble_proto(fields))
    headers = {
        "Host":              "loginbp.ppmainecoonghj.com",
        "User-Agent":        f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept":            "*/*",
        "Accept-Encoding":   "deflate, gzip",
        "X-GA-SV":           str(int(time.time())),
        "Authorization":     "Bearer",
        "X-GA":              "v1 1",
        "ReleaseVersion":    release_version,
        "Content-Type":      "application/x-www-form-urlencoded",
        "X-Unity-Version":   UNITY_VERSION,
        "Content-Length":    str(len(encrypted)),
    }

    with httpx.Client(verify=False, follow_redirects=True) as hx:
        resp = hx.post(MAJOR_REGISTER_URL, headers=headers,
                       content=encrypted, timeout=10.0)

    if resp.status_code != 200:
        raise Exception(f"MajorRegister HTTP {resp.status_code}: {resp.text[:120]}")

    return parse_proto(resp.content)


# ──────────────────────────────────────────────────────────
#  STEP 4 · BUILD LOGIN PAYLOAD
# ──────────────────────────────────────────────────────────
def build_major_login_payload(access_token, open_id, region="BD", platform=4,
                              client_ip=None, device_id=None,
                              release_version=DEFAULT_RELEASE):
    reg        = region.upper()
    plat_str   = str(platform)
    plat_int   = int(platform) if str(platform).isdigit() else 4
    now_val    = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())

    if not client_ip:
        pool      = REGIONAL_IPS.get(reg, REGIONAL_IPS["BD"])
        client_ip = random.choice(pool)
    if not device_id:
        device_id = f"Google|{uuid.uuid4()}"

    major_login = dict(REAL_CLIENT_PROFILE)
    major_login[107] = _VERCFG_SIGN_CACHE.get(reg, DEFAULT_VERCFG_SIGN)

    major_login.update({
        3:   now_val,
        4:   "free fire",
        5:   1 if plat_str in ("1", "4") else plat_int,
        7:   GAME_VERSION,
        11:  "CarrierDataNetwork",
        19:  device_id,
        20:  client_ip,
        21:  REGION_LANG.get(reg, "en"),
        22:  str(open_id),
        23:  plat_str,
        26:  reg,
        29:  str(access_token),
        30:  1,
        42:  "Cellular",
        73:  1,
        76:  1,
        78:  3,
        79:  2,
        81:  "64",
        83:  GAME_VERSION_CODE,
        85:  3,
        86:  "OpenGLES2",
        87:  8191,
        88:  plat_int,
        92:  random.randint(8000, 18000),
        93:  "android",
        95:  111107,
        97:  1,
        98:  1,
        99:  plat_str,
        100: plat_str,
        102: FIELD_102,
        108: FIELD_22,
    })

    if reg == "IND":
        major_login[57]  = "dd9d4c174e0472d34b7fd34bd5924bc9"
        major_login[73]  = 3
        major_login[74]  = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        major_login[76]  = 3
        major_login[77]  = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        major_login[90]  = "Mumbai"
        major_login[91]  = "A"
        major_login[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"

    return major_login


def _rel_candidates(release_version):
    rv = str(release_version or DEFAULT_RELEASE).strip() or DEFAULT_RELEASE
    if rv == "OB55":
        rv = "OB56"
    return [rv]


# ──────────────────────────────────────────────────────────
#  STEP 5 · MAJOR LOGIN
# ──────────────────────────────────────────────────────────
def send_major_login(session, access_token, open_id, region="BD", platform_type="4",
                     release_version=DEFAULT_RELEASE, client_ip=None, device_id=None):
    body = build_major_login_payload(
        access_token, open_id, region, platform_type,
        client_ip, device_id, release_version,
    )

    encrypted = aes_encrypt(assemble_proto(body))
    headers = {
        "Host":              "loginbp.ppmainecoonghj.com",
        "User-Agent":        f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept":            "*/*",
        "Accept-Encoding":   "deflate, gzip",
        "X-GA-SV":           str(int(time.time())),
        "Authorization":     "Bearer",
        "X-GA":              "v1 1",
        "ReleaseVersion":    release_version,
        "Content-Type":      "application/x-www-form-urlencoded",
        "X-Unity-Version":   UNITY_VERSION,
        "Content-Length":    str(len(encrypted)),
    }

    for rver in _rel_candidates(release_version):
        headers["ReleaseVersion"] = rver

        with httpx.Client(verify=False, follow_redirects=True) as hx:
            resp = hx.post(MAJOR_LOGIN_URL, headers=headers,
                           content=encrypted, timeout=10.0)

        if resp.status_code in (401, 500):
            continue

        if resp.status_code != 200 or len(resp.content) < 40:
            raise Exception(f"MajorLogin HTTP {resp.status_code}: {resp.text[:120]}")

        if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
            raise Exception("account banned / protection bypass")

        best, best_score, best_off = None, -1, 0
        for off in (0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4):
            if off >= len(resp.content):
                continue
            cand = parse_proto(resp.content[off:])
            if not cand:
                continue
            score = len(cand)
            if 8 in cand:  score += 100
            if 10 in cand: score += 50
            if score > best_score:
                best, best_score, best_off = cand, score, off
            if 8 in cand and 10 in cand:
                break

        if best and 8 in best:
            best["__RAW__"]    = resp.content
            best["__OFFSET__"] = best_off
            return best

    raise Exception("MajorLogin failed: no jwt after retries")


# ──────────────────────────────────────────────────────────
#  STEP 6 · CHOOSE REGION / NEWBIE
# ──────────────────────────────────────────────────────────
def send_choose_region(session, jwt, region, release_version=DEFAULT_RELEASE):
    encrypted = aes_encrypt(assemble_proto({1: region.upper()}))
    headers = {
        "Host":              "loginbp.ppmainecoonghj.com",
        "User-Agent":        f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept":            "*/*",
        "Accept-Encoding":   "deflate, gzip",
        "X-GA-SV":           str(int(time.time())),
        "Authorization":     f"Bearer {jwt}",
        "X-GA":              "v1 1",
        "ReleaseVersion":    release_version,
        "Content-Type":      "application/x-www-form-urlencoded",
        "X-Unity-Version":   UNITY_VERSION,
        "Content-Length":    str(len(encrypted)),
    }
    with httpx.Client(verify=False, follow_redirects=True) as hx:
        resp = hx.post(CHOOSE_REGION_URL, headers=headers,
                       content=encrypted, timeout=6.0)
    return resp.status_code, resp.content


def send_choose_newbie(session, access_token, jwt, release_version=DEFAULT_RELEASE):
    auth      = jwt or access_token
    encrypted = aes_encrypt(assemble_proto({1: 1, 2: 1, 3: 1}))
    headers = {
        "Host":              "loginbp.ppmainecoonghj.com",
        "User-Agent":        f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept":            "*/*",
        "Accept-Encoding":   "deflate, gzip",
        "X-GA-SV":           str(int(time.time())),
        "Authorization":     f"Bearer {auth}",
        "X-GA":              "v1 1",
        "ReleaseVersion":    release_version,
        "Content-Type":      "application/x-www-form-urlencoded",
        "X-Unity-Version":   UNITY_VERSION,
        "Content-Length":    str(len(encrypted)),
    }
    try:
        with httpx.Client(verify=False, follow_redirects=True) as hx:
            resp = hx.post(CHOOSE_NEWBIE_URL, headers=headers,
                           content=encrypted, timeout=6.0)
        return resp.status_code == 200
    except Exception:
        return False


# ──────────────────────────────────────────────────────────
#  STEP 7 · GET LOGIN DATA
# ──────────────────────────────────────────────────────────
def send_get_login_data(session, login_payload_dict, jwt,
                        server_url, release_version=DEFAULT_RELEASE):
    base     = server_url.rstrip("/")
    url      = f"{base}/GetLoginData"
    host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]

    encrypted = aes_encrypt(assemble_proto(login_payload_dict))
    headers = {
        "Host":              host_hdr,
        "User-Agent":        f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept":            "*/*",
        "Accept-Encoding":   "deflate, gzip",
        "X-GA-SV":           str(int(time.time())),
        "Authorization":     f"Bearer {jwt}",
        "X-GA":              "v1 1",
        "ReleaseVersion":    release_version,
        "Content-Type":      "application/x-www-form-urlencoded",
        "X-Unity-Version":   UNITY_VERSION,
        "Content-Length":    str(len(encrypted)),
    }

    try:
        with httpx.Client(verify=False, follow_redirects=True) as hx:
            resp = hx.post(url, headers=headers, content=encrypted, timeout=10.0)

        if resp.status_code != 200 or len(resp.content) < 20:
            return None

        for off in (0, 64, 48, 32, 16, 8, 4):
            if off >= len(resp.content):
                continue
            cand = parse_proto(resp.content[off:])
            if cand and any(k in cand for k in (6, 7, 14, 4, 1)):
                return cand
        return None
    except Exception:
        return None


# ──────────────────────────────────────────────────────────
#  NICKNAME RESOLVER  (UPDATED)
#  → always ends with 5 random superscript digits
# ──────────────────────────────────────────────────────────
SUPERSCRIPT_MAP = {
    "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
    "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
}


def to_superscript_digits(num_str):
    return "".join(SUPERSCRIPT_MAP.get(ch, ch) for ch in str(num_str))


def random_superscript_suffix():
    """Generate 5 random superscript digits, e.g. ¹²³⁴⁵ — changes every call."""
    digits = "".join(random.choice("0123456789") for _ in range(5))
    return to_superscript_digits(digits)


def resolve_nickname(custom_nick, index, total):
    """
    Always append 5 fresh random superscript digits at the end.
    Example:
      Name="RAFIN"  -> "RAFIN⁷³⁹⁰²"
      Name="RAFIN"  -> "RAFIN⁴⁸¹⁶⁵"   (next call — different)
    So the same base name can be reused forever.
    """
    if not custom_nick:
        base = f"RAFIN{random.randint(10000, 99999)}"
    else:
        nick = custom_nick.strip()

        # {} placeholder → index
        if "{}" in nick:
            base = nick.replace("{}", str(index))
        elif total > 1:
            base = f"{nick}{index}"
        else:
            base = nick

        # remove any trailing superscripts so we never duplicate
        base = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+$", "", base)

    # append 5 fresh random superscript digits every single time
    return base + random_superscript_suffix()


# ──────────────────────────────────────────────────────────
#  FULL ACCOUNT CREATION PIPELINE
# ──────────────────────────────────────────────────────────
def create_one(region, lang, retries, nickname_override=None, index=1, total=1):
    last_err = None
    region   = region.upper()

    client_ip = random.choice(REGIONAL_IPS.get(region, REGIONAL_IPS["BD"]))
    device_id = f"Google|{uuid.uuid4()}"

    for attempt in range(retries):
        try:
            session        = requests.Session()
            session.verify = False

            release_v, game_version, login_url, gop_url, app_version = \
                fetch_version_config(region, session)

            # 1) Guest register
            password = hashlib.sha256(os.urandom(32)).hexdigest().upper()
            uid      = register_guest(session, password)

            # 2) Token grant
            access_token, open_id = get_token(session, uid, password)

            # 3) Nickname (always gets fresh 5 superscript digits)
            nickname = resolve_nickname(nickname_override, index, total)

            # 4) MajorRegister
            reg_resp   = send_major_register(
                session, nickname, access_token, open_id, lang, release_v,
            )
            account_id = reg_resp.get(3) or reg_resp.get(1)
            if not account_id:
                raise Exception("no account_id from MajorRegister")

            # 5) MajorLogin (round 1)
            login1 = send_major_login(
                session, access_token, open_id, region, "4",
                release_v, client_ip, device_id,
            )
            jwt1 = login1.get(8)
            if isinstance(jwt1, bytes):
                jwt1 = jwt1.decode("utf-8", errors="ignore")
            if not jwt1:
                raise Exception("no jwt1")

            # 6) ChooseRegion if server_url missing
            if not login1.get(10):
                try:
                    send_choose_region(session, jwt1, region, release_v)
                except Exception:
                    pass
                login2 = send_major_login(
                    session, access_token, open_id, region, "4",
                    release_v, client_ip, device_id,
                )
            else:
                login2 = login1

            jwt2 = login2.get(8)
            if isinstance(jwt2, bytes):
                jwt2 = jwt2.decode("utf-8", errors="ignore")
            jwt = jwt2 or jwt1

            client_url = login2.get(10) or login1.get(10) or ""
            if isinstance(client_url, bytes):
                client_url = client_url.decode("utf-8", errors="ignore")
            client_url = str(client_url).strip()

            if region == "IND" and (
                "client.ind.freefiremobile.com" in client_url
                or "ppmainecoonghj.com" in client_url
            ):
                client_url = "https://clientbp.freefireind.in"

            # 7) ChooseNewbieChoice
            send_choose_newbie(session, access_token, jwt, release_v)

            # 8) GetLoginData
            login_data_payload = build_major_login_payload(
                access_token, open_id, region, "4",
                client_ip, device_id, release_v,
            )
            login_data_payload[99]  = "0"
            login_data_payload[103] = 1

            ld = send_get_login_data(
                session, login_data_payload, jwt, client_url, release_v,
            )

            level, exp = 1, 0
            if ld:
                try:
                    level = int(ld.get(6, 2) or 2)
                    exp   = int(ld.get(7, 48) or 48)
                    nick_ld = ld.get(4)
                    if isinstance(nick_ld, str) and nick_ld:
                        nickname = nick_ld
                except Exception:
                    level, exp = 2, 48

            server_time = login2.get(21) or login1.get(21) or int(time.time())
            try:
                server_time = int(server_time)
            except Exception:
                server_time = int(time.time())

            return {
                "uid":             uid,
                "password":        password,
                "nickname":        nickname,
                "open_id":         open_id,
                "access_token":    access_token,
                "account_id":      str(account_id),
                "region":          region,
                "jwt":             jwt,
                "client_url":      client_url,
                "server_time":     server_time,
                "release_version": release_v,
                "game_version":    game_version,
                "client_ip":       client_ip,
                "level":           level,
                "exp":             exp,
                "activation":      True,
                "activated":       True,
                "status":          "ACTIVE",
                "made_by":         AUTHOR,
            }

        except Exception as e:
            last_err = str(e)
            if attempt < retries - 1:
                time.sleep(2 ** attempt)

    return {"error": last_err or "failed after retries"}


# ──────────────────────────────────────────────────────────
#  FLASK ROUTES
# ──────────────────────────────────────────────────────────
@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "author":         AUTHOR,
        "version":        VERSION,
        "title":          "RAFIN-TxT Free Fire Account Generator",
        "endpoint":       "/TxT",
        "example":        "/TxT?Region=BD&Gen=2&Name=RAFIN",
        "valid_regions":  sorted(VALID_REGIONS),
        "custom_name":    "Use &Name=RAFIN — 5 random superscript digits (¹²³⁴⁵) are auto-added every time",
        "status":         "online",
        "hosted_on":      "vercel.app",
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "author": AUTHOR}), 200


@app.route("/TxT", methods=["GET"])
def TxT():
    region = (request.args.get("Region") or "").strip().upper()
    if region not in VALID_REGIONS:
        return jsonify({
            "author": AUTHOR,
            "error":  "invalid region",
            "valid":  sorted(VALID_REGIONS),
        }), 400

    try:
        gen = int(request.args.get("Gen", "1"))
    except ValueError:
        return jsonify({"author": AUTHOR, "error": "Gen must be an integer"}), 400
    if gen <= 0:
        return jsonify({"author": AUTHOR, "error": "Gen must be > 0"}), 400
    if gen > 50:
        return jsonify({"author": AUTHOR, "error": "Gen too large (max 50 per request)"}), 400

    try:
        threads = int(request.args.get("Threads", "5"))
        if threads <= 0:
            threads = 5
    except ValueError:
        threads = 5

    try:
        retries = int(request.args.get("Retries", "3"))
        if retries <= 0:
            retries = 3
    except ValueError:
        retries = 3

    nickname_override = (request.args.get("Name") or "").strip() or None
    lang              = REGION_LANG.get(region, "en")
    started           = time.time()

    accounts, errors = [], []

    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [
            pool.submit(create_one, region, lang, retries,
                        nickname_override, i + 1, gen)
            for i in range(gen)
        ]
        for fut in as_completed(futures):
            r = fut.result()
            if r.get("error"):
                errors.append(r["error"])
            else:
                accounts.append(r)

    elapsed = round(time.time() - started, 2)

    return jsonify({
        "author":      AUTHOR,
        "region":      region,
        "requested":   gen,
        "generated":   len(accounts),
        "failed":      len(errors),
        "elapsed_sec": elapsed,
        "accounts":    accounts,
        "errors":      errors,
    })


# ──────────────────────────────────────────────────────────
#  ENTRY (for local run only — Vercel uses app directly)
# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 RAFIN-TxT Generator v{VERSION} starting on port {port}")
    print(f"📌 Example: http://localhost:{port}/TxT?Region=BD&Gen=1&Name=RAFIN")
    app.run(host="0.0.0.0", port=port, threaded=True)