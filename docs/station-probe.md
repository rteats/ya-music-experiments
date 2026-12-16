# Station capability probe

After the account metadata experiment, the next engineering question is
whether the speaker can host a native audio adapter. Run this read-only
inventory over the SSH service already configured by the device owner.

```powershell
git pull
powershell -NoProfile -ExecutionPolicy Bypass -File .\run-station-probe.ps1 -Station YOUR_STATION_IP
```

The default SSH port is 2222 and user is root. Override with `-Port` or
`-User` if needed. If `%USERPROFILE%\\AliceLab\\alice_ed25519` exists, the launcher uses it automatically. For a different key, pass `-IdentityFile` with the local path. Never send or upload the private key.

The script runs on the speaker over standard input; it does
not install software, write device files, change audio settings, read account
data, or send network requests from the device. It records architecture,
kernel, user-space bitness (if getconf is installed), memory, free space,
availability of selected executables and count of generic ALSA playback
devices. It checks a short list of common dynamic loader paths.

Attach station-report.txt to the research chat, not a public issue. Missing
tools or unknown fields are valid results. A successful capability report
is not a successful playback test; actual source decoding, audio arbitration
and entitlement must be verified separately. Full music playback requires
content that the account/source authorizes.
