# Native playback smoke test

This prototype decodes a local, authorized MP3 using the public-domain
(CC0) minimp3 library and feeds raw PCM to the existing ALSA aplay command.
No remote music endpoint, token, network request, DRM handling or volume
change is included. The CI test uses an original quiet two-second sine tone.
The decoder is not yet a streaming player and does not implement audio focus.

1. Open the **Station native player** workflow in GitHub Actions. Download and
   extract the **station-player-test** artifact from a successful run.
2. On the Windows computer, with ADB already enabled on your own speaker:

```powershell
git pull
powershell -NoProfile -ExecutionPolicy Bypass -File .\run-station-player.ps1 -Station YOUR_STATION_IP -BundleDir "$HOME\Downloads\station-player-test"
```

Change the bundle path to the folder containing the two executable files and
test-tone.mp3. The script uploads them to a randomly named temporary directory,
plays the short tone and removes the files afterwards. It does not change
volume, launch persistent services or modify the firmware.

If the binary cannot execute, try the other ABI via `-Abi armhf`. If /tmp is
mounted with noexec, try `-DeviceBase /data`; this only creates a temporary
directory and removes it after the run. Attach station-player-report.txt
and tell us whether the tone was audible. The result is not proof of
music-service playback entitlement or coexistence with the voice assistant.

## Voice coexistence test

Use the current artifact (it includes voice-tone.mp3, a quiet 20-second
synthetic tone). The old artifact also works if you supply your own authorized
local MP3 via `-AudioFile`.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run-station-player.ps1 -Station YOUR_STATION_IP -BundleDir "$HOME\Downloads\station-player-test" -VoiceTest
```

While audio plays, ask Alice what time it is. Then ask it to stop. Report
whether the assistant responded audibly, whether the test audio was
interrupted or mixed, and whether it stopped before the end. The launcher
records player timing and publicly named system D-Bus services (read-only
ListNames); it does not record voice, transcripts, logs, or messages sent by
other services. No volume or firmware changes are performed.
