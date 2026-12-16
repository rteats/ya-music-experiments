# Quasar D-Bus interface discovery

The Station native-player test confirmed that the stock assistant can respond
while a separate native player uses ALSA. The 20-second test completed normally;
a pause icon alone does not demonstrate control over our player.

The next diagnostic calls only the standard D-Bus Introspect method on the
existing ru.yandex.quasar service. It records object paths, method/signal names,
type signatures and property declarations. It does not call Quasar methods,
get/set property values, monitor traffic, read logs, or collect credentials.
Traversal is bounded; unavailable objects are normal.

```powershell
git pull
python tools/quasar_probe.py --station 192.168.137.148
```

Attach quasar-report.json privately. If no introspection is advertised, do
not assume the service can be used to control external playback.
