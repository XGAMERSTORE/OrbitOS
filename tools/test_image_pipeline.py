#!/usr/bin/env python3
"""Integration test: real compiled APK + synthetic EXT4, never stock or device."""
import hashlib
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("builder", ROOT / "tools/build_a1612_image.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class ImagePipeline(unittest.TestCase):
    def test_candidate(self):
        apk = pathlib.Path(sys.argv[1]).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            tree = root / "tree"
            (tree / "app/MyWatch").mkdir(parents=True)
            (tree / "app/MyWatch/MyWatch.apk").write_bytes(b"stock launcher placeholder")
            (tree / "build.prop").write_text(
                "ro.build.huami.model=A1612\nro.product.name=huangheUS\n"
                "ro.build.display.id=huangheUS-2.8.5.0\n"
                "ro.build.version.sdk=22\nro.product.cpu.abi=mips\n")
            stock = root / "stock.img"
            with stock.open("wb") as f:
                f.truncate(64 * 1024 * 1024)
            subprocess.run(["mke2fs", "-q", "-F", "-t", "ext4", "-d", str(tree), str(stock)], check=True)
            before = builder.sha(stock)
            # Override the real stock constants only inside this synthetic test.
            builder.STOCK_SHA256 = before
            builder.SIZE = stock.stat().st_size
            out = root / "candidate.img"
            result = builder.build(stock, apk, out, sys.argv[2], sys.argv[3])
            self.assertEqual(builder.sha(stock), before)
            self.assertEqual(result["apk_sha256"], builder.sha(apk))
            self.assertEqual(result["image_sha256"], builder.sha(out))
            self.assertEqual(stock.stat().st_size, out.stat().st_size)
            self.assertTrue(out.with_suffix(".img.json").is_file())
            with self.assertRaises(ValueError):
                builder.build(stock, apk, out, sys.argv[2], sys.argv[3])
            with stock.open("r+b") as f:
                f.write(b"corrupt")
            with self.assertRaisesRegex(ValueError, "Stock system image differs"):
                builder.build(stock, apk, root / "bad.img", sys.argv[2], sys.argv[3])
            self.assertFalse((root / "bad.img").exists())

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: test_image_pipeline.py watch.apk aapt apksigner")
    unittest.main(argv=[sys.argv[0]])
