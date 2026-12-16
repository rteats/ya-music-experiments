# Research checkpoint

## Confirmed on the target Station Mini 3

- AArch64 native static MP3 decoder successfully produced audible audio through ALSA.
- The stock assistant answered spoken questions during separate native playback.
- A pause icon appeared in response to a spoken stop command, but the
  independent player decoded the entire test file. External-player transport
  control is not yet demonstrated.
- Quasar D-Bus introspection exposed Bluetooth GATT interfaces, not an
  external media control interface in the inspected object tree.
- The stock media daemon exists; the Glagol listener was not active when
  tested. This is a snapshot, not proof of permanent unavailability.

## Music account experiment

Device-authorized metadata operations (search, favorites, playlists and
personal wave) succeeded. In a bounded sample on an account without Plus,
the service declared no sampled track fully available without permission;
preview duration was declared. No full audio bytes or preview bytes were
requested. The results are metadata, not a proof of playback authorization
or a complete catalog survey.

## Decision gate

Keep the native playback engine independent of the catalog source. Before
building a full service adapter, select an authorized source of audio:
- music service access with appropriate playback entitlement;
- content explicitly offered for full playback without additional entitlement;
- user-owned or licensed files and authorized public streams.

Search and recommendation metadata alone cannot be treated as permission
to retrieve full recordings. No credential extraction, identity spoofing,
certificate replacement or subscription-access workaround is planned.
Stock voice integration and autonomous startup remain open engineering work.
