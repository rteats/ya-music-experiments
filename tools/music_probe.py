"""Report account-authorized music capabilities; never print credentials."""
import argparse
import getpass
import json
import logging
import os
import time

# Third-party HTTP debug output may contain credentials.
logging.disable(logging.CRITICAL)


def check(name, operation):
    start = time.monotonic()
    try:
        details = operation()
        result = {"operation": name, "status": "ok", **details}
    except Exception as exc:
        # Exception messages may contain URL parameters or response bodies.
        result = {"operation": name, "status": "error",
                  "error_type": type(exc).__name__}
    result["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    return result


def require(value):
    if value is None:
        raise ValueError("Empty server response")
    return value


def search_metadata(client, query):
    result = require(client.search(query, type_="track"))
    tracks = getattr(result, "tracks", None)
    return {"returned_tracks": len(getattr(tracks, "results", None) or [])}


def favorites_metadata(client):
    result = require(client.users_likes_tracks())
    return {"returned_tracks": len(getattr(result, "tracks", None) or [])}


def wave_metadata(client):
    # Creating a session may update the last wave on the account.
    # No playback events or preference changes are submitted.
    session = require(client.rotor_session_new(["user:onyourwave"],
                                               include_tracks_in_response=True))
    return {"session_created": bool(getattr(session, "radio_session_id", None)),
            "returned_items": len(getattr(session, "sequence", None) or [])}


def run(client, query, wave=False):
    results = [check("search", lambda: search_metadata(client, query)),
               check("favorites", lambda: favorites_metadata(client))]
    if wave:
        results.append(check("wave_metadata", lambda: wave_metadata(client)))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="instrumental")
    parser.add_argument("--wave", action="store_true",
                        help="Create a wave session; may update last wave")
    args = parser.parse_args()
    from yandex_music import Client

    token = os.environ.get("YM_TOKEN") or getpass.getpass("Authorized token: ")
    if not token.strip():
        parser.error("An authorized token is required")
    try:
        client = Client(token).init()
    except Exception as exc:
        print(json.dumps({"operation": "init", "status": "error",
                          "error_type": type(exc).__name__}))
        return 2
    results = run(client, args.query, args.wave)
    print(json.dumps(results, indent=2))
    return int(any(r["status"] != "ok" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
