#!/bin/sh
# Read-only capability inventory; no credentials, logs, network or process args.
set -u
printf 'schema_version=2\n'
printf 'architecture=%s\n' "$(uname -m 2>/dev/null || echo unknown)"
printf 'kernel=%s\n' "$(uname -r 2>/dev/null || echo unknown)"
printf 'userspace_bits=%s\n' "$(getconf LONG_BIT 2>/dev/null || echo unknown)"
printf 'memory_total_kib=%s\n' "$(awk '/^MemTotal:/ {print $2; exit}' /proc/meminfo 2>/dev/null)"
printf 'memory_available_kib=%s\n' "$(awk '/^MemAvailable:/ {print $2; exit}' /proc/meminfo 2>/dev/null)"
for dir in /data /tmp; do
    key=${dir#/}
    if [ -d "$dir" ]; then
        printf '%s_free_kib=%s\n' "$key" "$(df -Pk "$dir" 2>/dev/null | awk 'NR==2 {print $4}')"
        if [ -w "$dir" ]; then printf '%s_writable=yes\n' "$key"; else printf '%s_writable=no\n' "$key"; fi
    else
        printf '%s_present=no\n' "$key"
    fi
done
for cmd in aplay amixer ffmpeg ffprobe mpg123 gst-launch-1.0 gst-inspect-1.0 sox pactl pulseaudio pipewire pw-play python3 busybox curl wget openssl readelf file dbus-send busctl timeout; do
    if command -v "$cmd" >/dev/null 2>&1; then
        printf 'command.%s=yes\n' "$cmd"
    else
        printf 'command.%s=no\n' "$cmd"
    fi
done
playback=0
for dev in /dev/snd/pcm*p; do
    if [ -e "$dev" ]; then playback=$((playback + 1)); fi
done
printf 'alsa_playback_devices=%s\n' "$playback"
if [ -r /proc/asound/cards ]; then
    printf 'alsa_cards=%s\n' "$(awk '/^[[:space:]]*[0-9]+[[:space:]]+\[/ {n++} END {print n+0}' /proc/asound/cards)"
else
    printf 'alsa_cards=unknown\n'
fi
# Check common runtime loader paths without printing filesystem contents.
for loader in /lib/ld-linux-armhf.so.3 /lib/ld-linux-aarch64.so.1 /lib/ld-musl-armhf.so.1 /lib/ld-musl-aarch64.so.1 /lib64/ld-linux-aarch64.so.1 /lib/ld-linux.so.3; do
    if [ -e "$loader" ]; then printf 'loader=%s\n' "$loader"; fi
done
# Only check presence of known stock multimedia components, not their config.
for item in maind q; do
    if [ -x "/system/vendor/quasar/$item" ]; then
        printf 'stock.%s=yes\n' "$item"
    else
        printf 'stock.%s=no\n' "$item"
    fi
done
gst_count=0
for lib in /system/vendor/quasar/libgst*.so* /system/vendor/quasar/libs/libgst*.so* /usr/lib/libgst*.so* /usr/lib/gstreamer-1.0/libgst*.so*; do
    if [ -f "$lib" ]; then gst_count=$((gst_count + 1)); fi
done
printf 'stock.gstreamer_library_matches=%s\n' "$gst_count"
# Inspect only the LISTEN bit for two already documented ports; no addresses,
# traffic, process owners, tokens or attempts to connect.
listener() {
    port="$1"
    if [ ! -r /proc/net/tcp ] && [ ! -r /proc/net/tcp6 ]; then
        printf 'unknown'
        return
    fi
    awk -v target="$port" '$4=="0A" && $2 ~ (":" target "$") { found=1 } END {printf "%s", found?"yes":"no"}' /proc/net/tcp /proc/net/tcp6 2>/dev/null
}
printf 'stock.glagol_1961_listening=%s\n' "$(listener 07A9)"
printf 'stock.voice_9875_listening=%s\n' "$(listener 2693)"
printf 'probe_complete=yes\n'
