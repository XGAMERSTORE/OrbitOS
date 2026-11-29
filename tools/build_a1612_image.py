#!/usr/bin/env python3
"""Build a candidate A1612 system image offline. Never touches a watch.

Linux/WSL requirements: e2fsprogs, Android SDK build-tools (aapt, apksigner).
The original MyWatch launcher and all stock partitions remain untouched.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

STOCK_SHA256 = "567697144bc26eead0f6af5f503f92e3a4fa2deb5d55d19417320491078b4a49"
SIZE = 864026624
DEST = "/app/OrbitHome"
LABEL = b"u:object_r:system_file:s0\x00"

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()

def run(*args, cwd=None):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
    return p.stdout

def build(stock, apk, out, aapt, signer):
    stock, apk, out = (Path(x).resolve() for x in (stock, apk, out))
    manifest = out.with_suffix(out.suffix + ".json")
    if out.exists() or manifest.exists():
        raise ValueError("Output must not exist")
    if stock.stat().st_size != SIZE or sha(stock) != STOCK_SHA256:
        raise ValueError("Stock system image differs from verified A1612 2.8.5.0")
    if not out.parent.is_dir():
        raise ValueError("Output directory must exist")
    info = run(aapt, "dump", "badging", str(apk))
    if not re.search(r"^package: name='cz\.orbitos\.watch'", info, re.M):
        raise ValueError("Wrong APK package")
    m = re.search(r"^sdkVersion:'(\d+)'", info, re.M)
    if not m or int(m.group(1)) > 22:
        raise ValueError("APK is not compatible with API 22")
    run(signer, "verify", "--min-sdk-version", "22", "--max-sdk-version", "22", str(apk))
    with zipfile.ZipFile(apk) as z:
        if z.testzip() or "classes.dex" not in z.namelist():
            raise ValueError("Invalid APK")
        if any(n.startswith("lib/") and n.endswith(".so") and not n.startswith("lib/mips/") for n in z.namelist()):
            raise ValueError("Unexpected non-MIPS native library")
    run("e2fsck", "-f", "-n", str(stock))
    with tempfile.TemporaryDirectory(prefix="orbit-rom-", dir=out.parent) as d:
        tmp = Path(d)
        img = tmp / "candidate.img"
        shutil.copyfile(stock, img)
        shutil.copyfile(apk, tmp / "payload.apk")
        (tmp / "context.bin").write_bytes(LABEL)
        def dbg(command, write=False):
            return run("debugfs", *(["-w"] if write else []), "-R", command, str(img), cwd=tmp)
        props = dbg("cat /build.prop")
        for line in ("ro.build.huami.model=A1612", "ro.product.name=huangheUS", "ro.build.display.id=huangheUS-2.8.5.0", "ro.build.version.sdk=22", "ro.product.cpu.abi=mips"):
            if line not in props.splitlines():
                raise ValueError("Stock properties mismatch: " + line)
        for command in ("mkdir " + DEST, "write payload.apk " + DEST + "/OrbitHome.apk"):
            dbg(command, True)
        for path, mode in ((DEST, "040755"), (DEST + "/OrbitHome.apk", "0100644")):
            for field, value in (("uid", "0"), ("gid", "0"), ("mode", mode)):
                dbg("set_inode_field " + path + " " + field + " " + value, True)
            dbg("ea_set -f context.bin " + path + " security.selinux", True)
            (tmp / "readcontext.bin").unlink(missing_ok=True)
            dbg("ea_get -f readcontext.bin " + path + " security.selinux")
            if (tmp / "readcontext.bin").read_bytes() != LABEL:
                raise ValueError("SELinux context verification failed")
            stat = dbg("stat " + path)
            expected = "0755" if path == DEST else "0644"
            if not re.search(r"Mode:\s+" + expected + r"\b", stat) or not re.search(r"User:\s+0\s+Group:\s+0\b", stat):
                raise ValueError("Inode metadata verification failed")
        dbg("dump " + DEST + "/OrbitHome.apk extracted.apk")
        if sha(tmp / "extracted.apk") != sha(apk):
            raise ValueError("APK round-trip differs")
        if "MyWatch.apk" not in dbg("ls /app/MyWatch"):
            raise ValueError("Original launcher not found")
        run("e2fsck", "-f", "-n", str(img))
        if img.stat().st_size != SIZE:
            raise ValueError("Image size changed")
        result = {"target": "A1612 / huangheUS-2.8.5.0", "stock_sha256": STOCK_SHA256,
                  "apk_sha256": sha(apk), "image_sha256": sha(img), "image_bytes": SIZE,
                  "status": "CANDIDATE ONLY; boot/restore/partition capacity not tested",
                  "home": "Stock launcher preserved; Orbit installed as alternative HOME; default HOME not forced"}
        img.rename(out)
        manifest.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--apk", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--aapt", default="aapt")
    p.add_argument("--apksigner", default="apksigner")
    a = p.parse_args()
    try:
        print(json.dumps(build(a.stock, a.apk, a.out, a.aapt, a.apksigner), indent=2))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as e:
        p.error(str(e) + ("\n" + str(e.stdout) if isinstance(e, subprocess.CalledProcessError) else ""))

if __name__ == "__main__":
    main()
