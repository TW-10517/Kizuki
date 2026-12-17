"""Phase 0 check 0: this PC. RAM, GPU, Windows, Teams, Japanese OCR, Ollama, SQLCipher.

Run first. Writes output/check_0_system.json. Reads nothing from Teams.
"""
import ctypes
import json
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def ram_gb():
    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return round(m.ullTotalPhys / 1024 ** 3, 1)


def powershell(cmd):
    try:
        return subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                              capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:
        return f"error: {e}"


def ocr_languages():
    try:
        from winrt.windows.media.ocr import OcrEngine
        langs = [l.language_tag for l in OcrEngine.available_recognizer_languages]
        return {"languages": langs, "japanese": any(t.startswith("ja") for t in langs),
                "max_image_dimension": OcrEngine.max_image_dimension}
    except Exception as e:
        return {"error": str(e)}


def ollama():
    try:
        with urllib.request.urlopen(CFG["ollama_url"] + "/api/tags", timeout=5) as r:
            models = [m["name"] for m in json.loads(r.read())["models"]]
        return {"reachable": True, "models": models}
    except Exception as e:
        return {"reachable": False, "error": str(e)}


def sqlcipher():
    try:
        import sqlcipher3  # noqa: F401
        return {"importable": True}
    except Exception as e:
        return {"importable": False, "error": str(e)}


def main():
    teams = powershell("Get-Process ms-teams -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path")
    gpu = powershell("Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name + ' | ' + [math]::Round($_.AdapterRAM/1GB,1) + ' GB' }")
    result = {
        "check": "0_system",
        "windows": platform.platform(),
        "python": sys.version.split()[0],
        "ram_gb": ram_gb(),
        "gpu": gpu.splitlines(),
        "new_teams_running": bool(teams),
        "teams_path": teams,
        "ocr": ocr_languages(),
        "ollama": ollama(),
        "sqlcipher": sqlcipher(),
    }
    ok = result["ram_gb"] >= 15 and result["new_teams_running"] and result["ocr"].get("japanese")
    result["summary"] = "OK" if ok else "SEE ITEMS (RAM < 16 GB, Teams not running, or no Japanese OCR)"
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "check_0_system.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
