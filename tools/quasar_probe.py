"""Read-only introspection of the owner's Station system D-Bus service."""
import argparse
from collections import deque
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

DEST = "ru.yandex.quasar"
SEEDS = ("/", "/ru/yandex/quasar", "/ru/yandex/Quasar", "/org/mpris/MediaPlayer2")
LIMIT = 16
SEGMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,39}\Z")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_.]{0,127}\Z")
SIGNATURE = re.compile(r"[a-zA-Z0-9{}()]{1,48}\Z")


def valid_path(path):
    return path == "/" or (path.startswith("/") and
        all(SEGMENT.fullmatch(part) for part in path[1:].split("/")))


def describe(raw, path):
    if len(raw) > 262144:
        raise ValueError("introspection too large")
    start = raw.find("<node")
    end = raw.rfind("</node>")
    if start < 0:
        raise ValueError("no node")
    # Ignore the external DTD and any transport prefix. No D-Bus values are read.
    root = ET.fromstring(raw[start:end + len("</node>")] if end >= 0 else raw[start:].strip())
    if root.tag != "node":
        raise ValueError("unexpected document")
    interfaces = []
    for interface in root.findall("interface"):
        name = interface.get("name", "")
        if not IDENT.fullmatch(name):
            continue
        members = []
        for member in interface:
            member_name = member.get("name", "")
            if member.tag not in ("method", "signal", "property") or not IDENT.fullmatch(member_name):
                continue
            args = []
            for arg in member.findall("arg"):
                sig = arg.get("type", "")
                if SIGNATURE.fullmatch(sig):
                    args.append({"type": sig, "direction": arg.get("direction", "unspecified")
                                 if arg.get("direction") in ("in", "out") else "unspecified"})
            row = {"kind": member.tag, "name": member_name, "args": args}
            if member.tag == "property":
                sig = member.get("type", "")
                if SIGNATURE.fullmatch(sig):
                    row["type"] = sig
                access = member.get("access")
                if access in ("read", "write", "readwrite"):
                    row["access"] = access
            members.append(row)
        interfaces.append({"name": name, "members": members})
    children = []
    for child in root.findall("node"):
        name = child.get("name", "")
        if SEGMENT.fullmatch(name):
            children.append(path.rstrip("/") + "/" + name)
    return interfaces, children


def discover(fetch):
    pending = deque(SEEDS)
    seen = set()
    objects = []
    while pending and len(seen) < LIMIT:
        path = pending.popleft()
        if path in seen or not valid_path(path):
            continue
        seen.add(path)
        try:
            interfaces, children = describe(fetch(path), path)
            objects.append({"path": path, "status": "ok", "interfaces": interfaces})
            pending.extend(children[:LIMIT])
        except (ValueError, ET.ParseError, OSError, subprocess.SubprocessError) as exc:
            objects.append({"path": path, "status": "unavailable",
                            "error_type": type(exc).__name__})
    return {"schema_version": 1, "service": DEST, "objects": objects}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--station", required=True)
    parser.add_argument("--port", type=int, default=5555)
    parser.add_argument("--output", type=Path, default=Path("quasar-report.json"))
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9.-]+", args.station) or not 1 <= args.port <= 65535:
        parser.error("invalid station address or port")
    serial = f"{args.station}:{args.port}"
    subprocess.run(["adb", "connect", serial], check=True, timeout=15)
    subprocess.run(["adb", "-s", serial, "get-state"], check=True, timeout=10)

    def fetch(path):
        if not valid_path(path):
            raise ValueError("invalid object path")
        command = (f"dbus-send --system --print-reply=literal --reply-timeout=2000 "
                   f"--dest={DEST} {path} org.freedesktop.DBus.Introspectable.Introspect")
        result = subprocess.run(["adb", "-s", serial, "shell", command],
                                capture_output=True, timeout=5, check=True)
        return result.stdout.decode("utf-8", errors="replace")

    report = discover(fetch)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Attach", args.output, "to the project chat.")


if __name__ == "__main__":
    main()
