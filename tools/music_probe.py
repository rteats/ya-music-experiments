"""Check account-authorized metadata operations without exposing credentials."""
import argparse
from datetime import datetime, timezone
import getpass
import importlib.metadata
import json
import logging
import os
from pathlib import Path
import platform
import sys
import time

logging.disable(logging.CRITICAL)


def check(name, operation):
    start = time.monotonic()
    try:
        details = operation()
        result = {"operation": name, "status": "ok", **details}
    except Exception as exc:
        # Never serialize raw exceptions, response bodies, headers or URLs.
        result = {"operation": name, "status": "error",
                  "error_type": type(exc).__name__}
        response = getattr(exc, "response", None)
        code = getattr(response, "status_code", None)
        if isinstance(code, int) and 100 <= code <= 599:
            result["http_status"] = code
    result["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    return result


def require(value):
    if value is None:
        raise ValueError("Empty server response")
    return value


def account_metadata(client):
    status = require(client.account_status())
    account = require(status.account)
    plus = getattr(status, "plus", None)
    # Only boolean indicators; never export the account identity.
    return {"service_available": getattr(account, "service_available", None),
            "has_plus": getattr(plus, "has_plus", None)}


def playlists_metadata(client):
    result = require(client.users_playlists_list())
    count = len(result)
    return {"status": "ok" if count else "empty", "returned_playlists": count}


def search_metadata(client, query):
    result = require(client.search(query, type_="track"))
    tracks = getattr(result, "tracks", None)
    if tracks is None:
        return {"status": "empty", "returned_tracks": 0}
    count = len(tracks.results or [])
    return {"status": "ok" if count else "empty", "returned_tracks": count}


def favorites_metadata(client):
    result = require(client.users_likes_tracks())
    count = len(require(result.tracks))
    return {"status": "ok" if count else "empty", "returned_tracks": count}


def wave_metadata(client):
    session = require(client.rotor_session_new(["user:onyourwave"],
                                               include_tracks_in_response=True))
    created = bool(session.radio_session_id)
    sequence = session.sequence or []
    count = len(sequence)
    tracks = sum(getattr(item, "track", None) is not None for item in sequence)
    return {"status": "ok" if created and tracks else "empty",
            "session_created": created, "returned_items": count,
            "returned_tracks": tracks}


def run(client, query, wave=False):
    results = [check("account", lambda: account_metadata(client)),
               check("search", lambda: search_metadata(client, query)),
               check("favorites", lambda: favorites_metadata(client)),
               check("playlists", lambda: playlists_metadata(client))]
    if wave:
        results.append(check("wave_metadata", lambda: wave_metadata(client)))
    return results


def show_code(code):
    # Display only in the local terminal, never include in the report.
    print("Open the Yandex verification page:", code.verification_url, file=sys.stderr)
    print("Enter this temporary code:", code.user_code, file=sys.stderr)
    print("Confirm access in your browser.", file=sys.stderr)


def authenticate(client_class, auth, progress=lambda phase: None):
    progress("prepare")
    token = os.environ.get("YM_TOKEN")
    if auth == "token" and not token:
        token = getpass.getpass("Authorized token: ")
    if token and not token.strip():
        raise ValueError("Empty token")
    if auth == "token" and not token:
        raise ValueError("Missing token")
    client = client_class(token) if token else client_class()
    client.request.set_timeout(30)
    if not token:
        progress("request_device_code")

        def on_code(code):
            progress("await_confirmation")
            show_code(code)

        client.device_auth(on_code=on_code, timeout=300)
    progress("account_init")
    result = require(client.init())
    progress("complete")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="instrumental")
    parser.add_argument("--wave", action="store_true",
                        help="Create a wave session; may update last wave")
    parser.add_argument("--auth", choices=["device", "token"], default="device")
    parser.add_argument("--output", type=Path, default=Path("music-report.json"))
    args = parser.parse_args()
    report = {
        "schema_version": 4,
        "http_timeout_seconds": 30,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "platform": platform.system(),
        "library_version": None,
        "wave_requested": args.wave,
        "results": [],
        "playback_verified": False,
    }
    try:
        def load():
            from yandex_music import Client
            report["library_version"] = importlib.metadata.version("yandex-music")
            return Client

        state = {}
        auth_phase = "load_library"

        def progress(phase):
            nonlocal auth_phase
            auth_phase = phase

        def connect():
            state["client"] = authenticate(load(), args.auth, progress)
            return {}

        auth_result = check("auth", connect)
        auth_result["phase"] = auth_phase
        report["results"].append(auth_result)
        if auth_result["status"] == "ok":
            report["results"].extend(run(state["client"], args.query, args.wave))
        else:
            for name in ["account", "search", "favorites", "playlists"] + (["wave_metadata"] if args.wave else []):
                report["results"].append({"operation": name, "status": "skipped"})
    except KeyboardInterrupt:
        report["results"].append({"operation": "user_cancel", "status": "cancelled"})
    data = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    args.output.write_text(data, encoding="utf-8")
    print(data, end="")
    print("Report saved:", args.output, file=sys.stderr)
    return int(any(r["status"] not in ("ok", "empty") for r in report["results"]))


if __name__ == "__main__":
    raise SystemExit(main())
