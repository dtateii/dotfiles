#!/bin/sh
# Restart Polybar on connected outputs; i3 invokes this on reload.
killall -q -u "$(id -un)" polybar
attempt=0
while pgrep -u "$(id -u)" -x polybar >/dev/null; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 25 ]; then
        echo "Polybar did not stop within five seconds." >&2
        exit 1
    fi
    sleep 0.2
done
config="$HOME/.config/polybar/config"
if command -v xrandr >/dev/null; then
    for monitor in $(xrandr --query | awk '/ connected/ {print $1}'); do
        MONITOR="$monitor" polybar -c "$config" --reload top &
        MONITOR="$monitor" polybar -c "$config" --reload bottom &
    done
else
    polybar -c "$config" --reload top &
    polybar -c "$config" --reload bottom &
fi
