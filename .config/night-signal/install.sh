#!/bin/sh
set -eu
cd "$(dirname "$0")"
dir="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/night-signal"
font=NightSignalSigil-Regular.ttf
mkdir -p "$dir"
if [ -e "$dir/$font" ] && ! cmp -s "$font" "$dir/$font"; then
    case "$(sha256sum < "$dir/$font" | cut -d ' ' -f1)" in
        00596c4c7d3701b3f2f16cfeb629b8166545aaae77eca9f46db2709d94920b69) version=1.0 ;;
        11b1e048000d9f7b6cbb1751e959d7de05717cae6246e6ac73e296258a0a0a91) version=1.1 ;;
        015472429a46830b3704552f41f93c86443a2710779e79072ac133dd94d60429) version=1.2 ;;
        *) echo "Unrecognized existing font: $dir/$font. Back it up manually." >&2; exit 1 ;;
    esac
    backup="${XDG_STATE_HOME:-$HOME/.local/state}/night-signal/v$version.ttf"
    mkdir -p "$(dirname "$backup")"
    if [ ! -e "$backup" ]; then cp "$dir/$font" "$backup"; fi
    cmp "$dir/$font" "$backup"
fi
install -m 644 "$font" "$dir/$font"
fc-cache -f "$dir"
fc-match -f '%{family}  %{file}\n' 'Night Signal Sigil'
