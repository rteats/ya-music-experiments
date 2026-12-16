# APK research: baseline

## Inputs

- Original: Яндекс Музыка 2026.11.2 #172.1gpr (APKM).
  SHA-256: `32ce8bd16d5abe890b9d5bc6c21622c963d914a268dc94d5e241e1fc59718f4c`
- Nyandex v1.13.1 (APK), same application version.
  SHA-256: `fa0c9c4b91e4b02ed94354869eecf3b892041e621cbd74167e8e54904bfe35ab`

Files were provided by the project owner; APK binaries are not distributed in this repository.

## Verified static comparison

| Metric | Value |
|---|---:|
| Original base.apk entries | 4340 |
| Modified APK entries | 5131 |
| Common entry paths | 4339 |
| Identical common entries (SHA-256) | 4329 |
| Changed common entries | 10 |
| Original DEX count | 7 |
| Modified DEX count | 14 |
| Original native libraries across all splits | 12 |
| Modified native libraries | 12 |
| Identical native libraries | 12 |

Original base.apk contains no native libraries: the comparison includes separate architecture splits. Both distributions contain libraries for arm64-v8a, armeabi-v7a, x86, x86_64. This is a package-level result, not a Linux ABI compatibility test.

Changed common entries: AndroidManifest.xml, resources.arsc, assets/dexopt/baseline.prof, assets/dexopt/baseline.profm, classes.dex, classes3.dex through classes7.dex. classes2.dex is identical.

## Interpretation

Native libraries are unchanged; there is no evidence of an independently supplied native audio engine. DEX differences alone do not establish which behavioral changes are responsible for observed playback. No claims are made about the exact semantics of changed methods.

The owner reports that the Android variant can play music, start My Wave, search and access favorites. This is user-reported behavior, not an independent network test. An independent authorized client still needs separate validation.

## Acceptance matrix

| Function | Android observation | Independent client |
|---|---|---|
| Search | Works (owner report) | Not tested |
| Favorites | Works (owner report) | Not tested |
| My Wave | Works (owner report) | Not tested |
| Full playback | Works (owner report) | Not tested |

Next: test permitted operations with an account on a development machine; distinguish search results, recommendation metadata and actual authorized audio. Confirm playback using a local or otherwise authorized source on Bergamot. Investigate stock voice routing separately.

No dynamic APK analysis or live server calls were performed in this research step.
