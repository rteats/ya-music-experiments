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

## Stock media follow-up

Schema 2 additionally checks the presence of the known vendor maind and q
executables, counts matching GStreamer libraries, and checks whether TCP
listeners for ports 1961 and 9875 exist in the device's procfs. This does
not connect to these ports, read configurations, invoke vendor executables,
or extract credentials. A listening port is only a capability hint;
it does not imply support for arbitrary media or unauthenticated control.

The D-Bus discovery found Bluetooth GATT, not a media/voice control interface
on the inspected Quasar service. A possible alternative is account-authorized
local media control using the stock player, subject to device/firmware and
protocol support. No access-control bypass or TLS verification changes.

Community research:
- https://hackalice.me/internals/architecture/
- https://github.com/volodarskij/yandex-station-local-streaming
