# Nyandex v1.13.1 source audit and Station adaptation

## Source identity

The APK previously provided by the project owner names Nyandex v1.13.1 and
Yandex Music 2026.11.2 #172.1gpr. This is a supported combination in the
upstream manifest. Audit the corresponding release rather than current main.

- Upstream: https://github.com/Ser1-1y/nyandex/tree/v1.13.1
- Tag resolves to commit fc7ee1a8f2418100cc57a9188b8435eff76c29a4.
- Release published 2026-12-03; asset patches-1.13.1.mpp.
- Published asset SHA-256: 147775d90d3f1bfbf8bacc27cd57d795a477850187f383697afda2b747456b17.
- Manifest: https://github.com/Ser1-1y/nyandex/blob/v1.13.1/PATCHES.md

Review scope: 16 Music patch Kotlin files and 13 Music extension Java files
at the pinned revision. This is an upstream source review, not verification
that every selected patch was applied to the supplied APK. No patch code is
copied here. The upstream project is GPL-3.0.

## Findings

| Component class | Finding | Station consequence |
|---|---|---|
| Client entitlement | A distinct Plus patch changes Android-side entitlement behavior; it contains no separate HTTP transport or audio decoder. | There is no independent playback API implementation to port from this component. Service playback rights must be honored. |
| Account | Passport isolation is for coexistence of Android apps. | Reuse the already tested account-authorized metadata client instead of Android account infrastructure. |
| App signature and Firebase | Separate compatibility changes for APK re-signing and Firebase initialization. These are not TLS interception. | A native client has no repackaged Android APK. Neither mechanism is needed for the metadata client or ALSA player. |
| F_ckCensor extension | A separate feature substitutes certain changed/removed items using its external catalog. | Not evidence of normal catalog playback, and not a general authorized source of recordings. |
| Billing, promotions, privacy, settings | Android-specific purchase, interface and telemetry modifications. | No music transport, voice or decoding functionality to port. |
| Lyrics / interface | Optional LRCLIB, theme and UI functionality. | Out of scope for a speaker-only client; lyrics are separable if desired. |

The earlier package comparison found all twelve native library files
identical across the two packages. This supports the source-level conclusion
that Nyandex relies on the original application's native playback components.
It does not prove which runtime code path supplies audio for a particular track.
The external-catalog feature, if enabled, is another possible path for some
tracks.

The v1.14.0 release notes also describe a correction to the scope of the
client entitlement patch:
https://github.com/Ser1-1y/nyandex/releases/tag/v1.14.0.
Do not infer that the different version's behavior applies to v1.13.1.

## Target architecture for Bergamot

```
Authenticated metadata provider (search / likes / playlists / wave)
                          |
                     queue items
                          |
              authorized audio source adapter
                          |
               native decoder --> ALSA
                          ^
                   transport control
                   (voice integration)
```

Already demonstrated:
- account-authenticated metadata for search, likes, playlists and wave;
- AArch64 local MP3 decoding with audible output on the speaker;
- stock assistant answering while independent playback is running.

Remaining:
- a supported, entitled source of actual audio; availability flags in the
  sampled non-Plus account did not declare full playback without permission;
- direct station-side authenticated metadata client and source adapter;
- queue and lifecycle management, voice transport commands, persistent startup.

No full-track audio endpoint has been tested by the probe. Metadata flags
alone cannot establish exact server enforcement or explain the Android
observation. Source review does not justify overriding entitlement or
reproducing Android signature changes. A full authorized media integration
can be built independently of Nyandex using these separated components.
