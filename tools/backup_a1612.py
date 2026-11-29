#!/usr/bin/env python3
"""Read-only backup of the confirmed stock A1612 partition layout. Never flashes."""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import tempfile

EXPECTED = {
    "ro.build.huami.model": "A1612",
    "ro.product.name": "huangheUS",
    "ro.build.display.id": "huangheUS-2.8.5.0",
    "ro.product.cpu.abi": "mips",
    "ro.build.version.sdk": "22",
}
PARTS = {"boot": "mmcblk0p1", "recovery": "mmcblk0p2", "system": "mmcblk0p7"}
BY_NAME = "/dev/block/platform/jzmmc_v1.2.0/by-name/"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--out", default="stock-backup-A1612")
    a = p.parse_args()
    adb = [a.adb]
    def run(*args):
        return subprocess.check_output(adb + list(args), stderr=subprocess.STDOUT, text=True, timeout=30).strip()
    def shell(*args):
        return run("shell", *args)
    devices = [x.split() for x in run("devices").splitlines()[1:] if x.strip()]
    if len(devices) != 1 or len(devices[0]) < 2 or devices[0][1] != "device":
        p.error("Connect exactly one authorized watch in normal Android mode.")
    for key, val in EXPECTED.items():
        if shell("getprop", key) != val:
            p.error("Stock identity mismatch: " + key)
    if not re.search(r"\buid=0\(root\)", shell("id")):
        p.error("ADB shell is not root. No partitions read. Do not flash or unlock again; use verified stock archive or separately reviewed recovery procedure.")
    mounts = shell("cat", "/proc/mounts")
    if not any(len(x.split()) >= 4 and x.split()[1:3] == ["/system", "ext4"] and "ro" in x.split()[3].split(",") for x in mounts.splitlines()):
        p.error("Expected read-only EXT4 system mount.")
    sizes = {}
    for name, block in PARTS.items():
        link = shell("ls", "-l", BY_NAME + name)
        if not link.endswith("-> /dev/block/" + block):
            p.error("Partition mapping mismatch: " + name)
        sectors = shell("cat", "/sys/class/block/" + block + "/size")
        if not sectors.isdigit() or int(sectors) == 0:
            p.error("Invalid size for " + name)
        sizes[name] = int(sectors) * 512
    out = pathlib.Path(a.out).resolve()
    if out.exists():
        p.error("Backup directory already exists; choose a new one.")
    if shutil.disk_usage(out.parent).free < sum(sizes.values()) + 64 * 1024 * 1024:
        p.error("Not enough free PC disk space.")
    out.mkdir()
    manifest = {"target": EXPECTED, "partitions": {}, "status": "unverified recovery; do not flash"}
    for name, block in PARTS.items():
        dest = out / (name + ".img")
        temp = out / (name + ".partial")
        print("Reading", name, sizes[name], "bytes...", flush=True)
        digest = hashlib.sha256()
        total = 0
        try:
            with tempfile.TemporaryFile() as err, temp.open("xb") as f:
                with subprocess.Popen(adb + ["exec-out", "cat", "/dev/block/" + block], stdout=subprocess.PIPE, stderr=err) as proc:
                    try:
                        while True:
                            chunk = proc.stdout.read(1024 * 1024)
                            if not chunk:
                                break
                            total += len(chunk)
                            if total > sizes[name]:
                                raise ValueError("Unexpected extra bytes")
                            digest.update(chunk)
                            f.write(chunk)
                        if proc.wait(timeout=30) or total != sizes[name]:
                            raise ValueError("ADB read failed or wrong image size")
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                            proc.wait()
            if name == "system":
                with temp.open("rb") as f:
                    f.seek(1080)
                    if f.read(2) != b"\x53\xef":
                        raise ValueError("Missing EXT4 superblock magic")
            temp.rename(dest)
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
        manifest["partitions"][name] = {"bytes": total, "sha256": digest.hexdigest(), "device": block}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Backup saved:", out, "Keep it private. Restore is not yet tested.")

if __name__ == "__main__":
    main()
