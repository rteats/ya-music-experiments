# Music capability probe

A minimal diagnostic against the account's existing authorized API access.
This uses the public third-party yandex-music library as a dependency, not code
copied from Nyandex.

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-probe.txt
.\.venv\Scripts\python.exe tools/music_probe.py --query "Linkin Park"
.\.venv\Scripts\python.exe tools/music_probe.py --query "Linkin Park" --wave
```

Supply an already authorized token at the hidden prompt (or YM_TOKEN locally).
Do not paste tokens into GitHub, CI logs, or chat. No account credentials are
included in reports. `--wave` is opt-in because it creates a recommendation
session and can update the last wave; no playback feedback is sent.

The JSON counts returned objects and records elapsed time and exception type.
An empty successful response is not proof of available content; a recommendation
session is not proof of audio entitlement. The probe does not download tracks,
alter account rights, extract credentials, or change preferences.
The tests use fake clients; they do not prove live service compatibility.

References:
- https://ym.marshal.dev/client/
- https://ym.marshal.dev/radio/
- https://ym.marshal.dev/yandex_music._client.search/

Next: validate live authorized access, then test playback separately with a
permitted source and verify audio focus on the Station.
