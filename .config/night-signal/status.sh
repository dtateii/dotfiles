#!/bin/sh
# Each module uses slot 2 (the Sigil font); the palette supplies state colors.
export LC_ALL=C
case "${1:-}" in
    bluetooth)
        icon=''
        color=745997
        if timeout 2 bluetoothctl show 2>/dev/null | grep -q 'Powered: yes'; then color=D493EB; fi ;;
    vpn)
        icon=''
        color=745997
        if timeout 3 nordvpn status 2>/dev/null | grep -q 'Status: Connected'; then color=7EAEAC; fi ;;
    spotify)
        icon=''
        status=$(playerctl --player=spotify status 2>/dev/null) || exit 0
        color=745997
        [ "$status" = Playing ] && color=D493EB
        # Remove embedded Polybar formatting openers from song metadata.
        song=$(playerctl --player=spotify metadata --format '{{artist}}: {{title}}' 2>/dev/null | tr '\n\r' '  ' | sed 's/%{/％{/g')
        [ -n "$song" ] || exit 0
        printf '%%{F#%s}%%{T2}%s%%{T-}%%{F-} %s\n' "$color" "$icon" "$song"
        exit 0 ;;
    *) exit 2 ;;
esac
printf '%%{F#%s}%%{T2}%s%%{T-}%%{F-}\n' "$color" "$icon"
