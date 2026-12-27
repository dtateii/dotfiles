#!/usr/bin/env bash
# Run as the desktop user after checking out the dotfiles into $HOME.
set -euo pipefail
case "${1:-}" in
    --check|'') ;;
    *) echo "Usage: $0 [--check]" >&2; exit 2 ;;
esac
cd "$HOME"
ns=.config/night-signal
units=(battery-watch.timer bluetooth-watch.service mana-stream.service)
missing=0
problem() { echo "Missing $1" >&2; missing=1; }
for tool in python3 notify-send dunstify dunstctl systemctl busctl upower fc-cache fc-match; do
    command -v "$tool" >/dev/null || problem "$tool"
done
/usr/bin/python -c 'from gi.repository import Gio, GLib' || problem 'system Python with python-gobject'
for file in "$ns"/{install.sh,NightSignalSigil-Regular.ttf,palette.ini,vpn.py,status.sh,battery.sh} \
    "$ns"/notifications/{bluetooth,bluetooth-warning,shield-critical,shield-normal}.png \
    .config/dunst/dunstrc .config/dunst/dunstrc.d/{90-battery-watch,91-bluetooth}.conf \
    .local/share/battery-watch/icons/{critical,warning}.png \
    .local/bin/{battery-watch,bluetooth-watch,mana-stream} \
    .config/systemd/user/battery-watch.service "${units[@]/#/.config/systemd/user/}"; do
    [[ -r "$file" ]] || problem "$file"
done
[[ -x .local/bin/battery-watch ]] || problem 'execute permission on battery-watch'
for tool in polybar xrandr playerctl bluetoothctl nordvpn pavucontrol; do
    command -v "$tool" >/dev/null || echo "Optional desktop command unavailable: $tool" >&2
done
for font in 'Share Tech Mono' 'MesloLGS NF'; do
    [[ $(fc-match -f '%{family}' "$font") == *"$font"* ]] || echo "Font unavailable: $font" >&2
done
(( missing == 0 )) || exit 1
echo 'Required commands and files present.'
[[ ${1:-} != --check ]] || exit 0
sh "$ns/install.sh"
systemctl --user daemon-reload
systemctl --user enable --now "${units[@]}"
for unit in "${units[@]}"; do
    systemctl --user is-active --quiet "$unit" || { echo "$unit is inactive" >&2; exit 1; }
done
echo 'Night Signal font and notification services ready.'
