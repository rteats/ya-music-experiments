import io
from pathlib import Path
import tempfile
import unittest
import zipfile

from tools.apk_inventory import report


def archive_bytes(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
    return stream.getvalue()


class InventoryTests(unittest.TestCase):
    def test_split_native_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / "original.apkm"
            modified = Path(tmp) / "modified.apk"
            library = "lib/armeabi-v7a/libaudio.so"
            original.write_bytes(archive_bytes({
                "base.apk": archive_bytes({"classes.dex": b"old",
                                           "asset": b"same"}),
                "split_config.armeabi_v7a.apk": archive_bytes({library: b"so"}),
            }))
            modified.write_bytes(archive_bytes({
                "classes.dex": b"new", "classes2.dex": b"extra",
                "asset": b"same", library: b"so",
            }))
            result = report(original, modified)
            self.assertEqual(result["original"]["dex_count"], 1)
            self.assertEqual(result["modified"]["dex_count"], 2)
            self.assertEqual(result["base_entries"]["changed"], ["classes.dex"])
            self.assertEqual(result["native_libraries"]["identical_count"], 1)
            self.assertEqual(result["native_libraries"]["added"], [])
            self.assertEqual(result["original"]["abis"], ["armeabi-v7a"])

    def test_changed_native_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.apk"
            b = Path(tmp) / "b.apk"
            name = "lib/arm64-v8a/libaudio.so"
            a.write_bytes(archive_bytes({name: b"old"}))
            b.write_bytes(archive_bytes({name: b"new"}))
            result = report(a, b)
            self.assertEqual(result["native_libraries"]["changed"], [name])
            self.assertEqual(result["native_libraries"]["identical_count"], 0)


if __name__ == "__main__":
    unittest.main()
