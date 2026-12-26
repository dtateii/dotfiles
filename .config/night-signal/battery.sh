#!/bin/sh
root=${SIGIL_POWER_ROOT:-/sys/class/power_supply}
ac=0
bat=
for d in "$root"/*; do
  [ -r "$d/type" ] || continue
  if [ -r "$d/scope" ] && grep -qx Device "$d/scope"; then continue; fi
  read -r type < "$d/type" || continue
  case "$type" in
    Battery)
      if [ -z "$bat" ] && [ -r "$d/capacity" ]; then bat=$d; fi ;;
    Mains|USB*|Wireless)
      if [ -r "$d/online" ] && grep -Eq '^[12]$' "$d/online"; then ac=1; fi ;;
  esac
done
[ -n "$bat" ] || { echo 'N/A'; exit 0; }
read -r pct < "$bat/capacity" || { echo 'N/A'; exit 0; }
case "$pct" in ''|*[!0-9]*) echo 'N/A'; exit 0;; esac
color=C2A6E8
if [ "$ac" = 1 ] || grep -qx Charging "$bat/status" 2>/dev/null; then
  icon=''; color=7EAEAC
elif [ "$pct" -le 10 ]; then icon=''; color=FF0F6B
elif [ "$pct" -le 20 ]; then icon=''; color=FFCA7A
elif [ "$pct" -ge 80 ]; then icon=''
else icon=''
fi
printf '%%{F#%s}%%{T2}%s%%{T-}%%{F-} %s%%\n' "$color" "$icon" "$pct"
