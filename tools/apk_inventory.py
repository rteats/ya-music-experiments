"""Compare ZIP payloads of APK/APKM files without executing them."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hashes(archive):
    result = {}
    for entry in archive.infolist():
        if entry.is_dir():
            continue
        if entry.filename in result:
            raise ValueError(f"Duplicate ZIP entry: {entry.filename}")
        result[entry.filename] = digest(archive.read(entry))
    return result


def native_files(entries):
    return {name: h for name, h in entries.items()
            if name.startswith("lib/") and name.endswith(".so")}


def inventory(path):
    with zipfile.ZipFile(path) as archive:
        if "base.apk" in archive.namelist():
            with zipfile.ZipFile(io.BytesIO(archive.read("base.apk"))) as base:
                entries = hashes(base)
            native = {}
            for entry in archive.infolist():
                if not entry.filename.endswith(".apk"):
                    continue
                with zipfile.ZipFile(io.BytesIO(archive.read(entry))) as split:
                    for name, h in native_files(hashes(split)).items():
                        if name in native and native[name] != h:
                            raise ValueError(f"Conflicting split library: {name}")
                        native[name] = h
        else:
            entries = hashes(archive)
            native = native_files(entries)
    return {
        "sha256": file_digest(path),
        "entries": entries,
        "native": native,
        "dex_count": sum(bool(re.fullmatch(r"classes(?:[0-9]+)?\.dex", n))
                         for n in entries),
        "abis": sorted({n.split("/")[1] for n in native}),
    }


def compare(a, b):
    common = a.keys() & b.keys()
    return {
        "original_count": len(a),
        "modified_count": len(b),
        "common_count": len(common),
        "identical_count": sum(a[n] == b[n] for n in common),
        "changed": sorted(n for n in common if a[n] != b[n]),
        "added": sorted(b.keys() - a.keys()),
        "removed": sorted(a.keys() - b.keys()),
    }


def report(original, modified):
    a, b = inventory(original), inventory(modified)
    return {
        "schema_version": 1,
        "original": {k: a[k] for k in ("sha256", "dex_count", "abis")},
        "modified": {k: b[k] for k in ("sha256", "dex_count", "abis")},
        "base_entries": compare(a["entries"], b["entries"]),
        "native_libraries": compare(a["native"], b["native"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("modified", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(report(args.original, args.modified), indent=2,
                      ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
