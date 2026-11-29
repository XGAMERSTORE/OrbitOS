#!/usr/bin/env python3
"""Import the documented community stock archive without executing its scripts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

ARCHIVE_MD5 = "6a585ccada2e6d673613721ff127243a"
MAX_IMAGE = 4 * 1024**3

def digest(path, algorithm):
    h = hashlib.new(algorithm)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def import_stock(archive, out):
    archive, out = Path(archive).resolve(), Path(out).resolve()
    if out.exists():
        raise ValueError("Output must not already exist")
    if digest(archive, "md5") != ARCHIVE_MD5:
        raise ValueError("Archive does not match published MD5; stop for review")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "stock"
        stage.mkdir()
        manifest = {"target": "A1612 / huangheUS-2.8.5.0", "archive_sha256": digest(archive, "sha256"), "archive_md5": ARCHIVE_MD5, "images": {}, "status": "imported only; not verified for flashing"}
        with zipfile.ZipFile(archive) as z:
            for name in ("boot.img", "system.img"):
                candidates = [i for i in z.infolist() if not i.is_dir() and Path(i.filename.replace("\\", "/")).name in (name, name + ".gz")]
                if len(candidates) != 1:
                    raise ValueError("Missing or ambiguous image: " + name)
                item = candidates[0]
                if item.file_size > MAX_IMAGE:
                    raise ValueError("Oversized archive member")
                dest = stage / name
                with z.open(item) as src, dest.open("xb") as dst:
                    reader = gzip.GzipFile(fileobj=src) if item.filename.endswith(".gz") else src
                    size = 0
                    try:
                        for chunk in iter(lambda: reader.read(1024 * 1024), b""):
                            size += len(chunk)
                            if size > MAX_IMAGE:
                                raise ValueError("Oversized expanded image")
                            dst.write(chunk)
                    finally:
                        if reader is not src:
                            reader.close()
                with dest.open("rb") as f:
                    header = f.read(8)
                    if name == "boot.img":
                        if header != b"ANDROID!":
                            raise ValueError("Unrecognized boot header")
                        fmt = "android-boot"
                    elif header[:4] == b"\x3a\xff\x26\xed":
                        fmt = "android-sparse"
                    else:
                        f.seek(1080)
                        if f.read(2) != b"\x53\xef":
                            raise ValueError("Unrecognized system format")
                        fmt = "ext4"
                manifest["images"][name] = {"size": size, "sha256": digest(dest, "sha256"), "format": fmt}
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        stage.rename(out)
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    p.add_argument("--out", default="stock-A1612-2.8.5.0")
    a = p.parse_args()
    try:
        print(json.dumps(import_stock(a.archive, a.out), indent=2))
    except (OSError, ValueError, zipfile.BadZipFile, EOFError) as e:
        p.error(str(e))

if __name__ == "__main__":
    main()
