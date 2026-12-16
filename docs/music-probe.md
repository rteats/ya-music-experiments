# Music capability probe

## Windows PowerShell

```powershell
git clone https://github.com/rteats/ya-music-experiments.git
cd ya-music-experiments
powershell -NoProfile -ExecutionPolicy Bypass -File .\run-probe.ps1
```

If already cloned, run git pull first instead of cloning again.

The launcher installs the pinned dependency into a local virtual environment,
runs unit tests, then starts the metadata probe with My Wave enabled.
Open the displayed Yandex verification page yourself, enter the temporary
device code, and approve access for the intended account. No password is entered
into the script. The device code and token are not recorded in the JSON file.
If device authorization is unavailable, an already authorized token can be
supplied using the hidden prompt: run the Python script with --auth token.
Do not send tokens, device codes, screenshots of login pages, or full URLs.

## Send results

Attach music-report.json from the repository directory to the project chat.
If setup fails before the report exists, send the installation error after
checking that it contains no credentials or private paths. Do not send APKs.

## Scope

Search, favorites and one My Wave session. Creating a wave session can update
the last wave. No playback events, downloads, preference mutations or access
control workarounds. The result contains counts, operation statuses, timing,
exception type and numeric HTTP status if available, plus runtime versions.
A nonempty metadata result is not proof of playback entitlement.
Tests exercise fake clients and verify library method signatures without
making live network requests.

References:
- https://ym.marshal.dev/token/
- https://ym.marshal.dev/radio/
- https://ym.marshal.dev/yandex_music._client.likes/

## Schema 5: availability signals

Search and My Wave results include aggregate counts of boolean availability
fields, and the favorites operation fetches full metadata for at most 20
favorite tracks. The report distinguishes true, false and absent/unknown
values of available, available_for_premium_users and
available_full_without_permission. It counts positive preview durations,
but does not fetch preview or full audio. These are service-provided
metadata signals, not authorization proofs. No IDs, track titles,
URLs or media bytes are exported. No access-control restrictions are bypassed.

Reference: https://ym.marshal.dev/yandex_music.track.track/
