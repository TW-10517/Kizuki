"""Phase 0 check 8: encrypted storage. SQLCipher first, DPAPI fallback.

Uses a throwaway database in output/, then removes it. No Teams data.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "output"


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _blob(data):
    buf = ctypes.create_string_buffer(data, len(data))
    return DATA_BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf


def dpapi(data, protect=True):
    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    blob_in, _keep = _blob(data)
    blob_out = DATA_BLOB()
    fn = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    if not fn(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise OSError("DPAPI call failed")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        kernel32.LocalFree(blob_out.pbData)


def test_sqlcipher():
    import sqlcipher3
    db = OUT / "test_cipher.db"
    key = os.urandom(32).hex()
    con = sqlcipher3.connect(str(db))
    con.execute(f"PRAGMA key = \"x'{key}'\"")
    con.execute("CREATE TABLE t(v TEXT)")
    con.execute("INSERT INTO t VALUES ('確認お願いします')")
    con.commit()
    con.close()
    raw = db.read_bytes()
    con = sqlcipher3.connect(str(db))
    con.execute(f"PRAGMA key = \"x'{key}'\"")
    ok = con.execute("SELECT v FROM t").fetchone()[0] == "確認お願いします"
    con.close()
    db.unlink()
    return {"works": ok, "plaintext_visible_on_disk": "確認".encode() in raw}


def main():
    OUT.mkdir(exist_ok=True)
    result = {"check": "8_storage"}
    try:
        result["sqlcipher"] = test_sqlcipher()
    except Exception as e:
        result["sqlcipher"] = {"works": False, "error": str(e)}
    try:
        secret = "テスト secret".encode()
        result["dpapi"] = {"works": dpapi(dpapi(secret), protect=False) == secret}
    except Exception as e:
        result["dpapi"] = {"works": False, "error": str(e)}
    sc = result["sqlcipher"].get("works") and not result["sqlcipher"].get("plaintext_visible_on_disk")
    result["decision"] = ("Use SQLCipher" if sc else
                          "Use fallback: SQLite + DPAPI-encrypted text fields" if result["dpapi"]["works"] else
                          "BLOCKED: neither works")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    (OUT / "check_8_storage.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
