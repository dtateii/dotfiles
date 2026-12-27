# Night Signal — Violet Tide

## Restore after checking out dotfiles

Run as your desktop user from a logged-in Arch session. Check dependencies first.

```sh
~/.config/night-signal/restore.sh --check
~/.config/night-signal/restore.sh
```

The second command installs the bundled Sigil font and enables and starts
`battery-watch.timer`, `bluetooth-watch.service` and `mana-stream.service`.
The timer invokes the battery service. Polybar runs the VPN watcher itself.
The script does not install packages, change VPN state or restart running bars.
Use BlueZ and UPower for device and battery events. The Python listeners need
`python-gobject`. Install Share Tech Mono and MesloLGS NF separately.
Review battery thresholds in `~/.local/bin/battery-watch` on different hardware.

Reload existing Dunst rules with `dunstctl reload`. Select `night-signal` via
`/theme` in Codex. The tracked theme link keeps personal Codex settings separate.

## Font and bar maintenance

Install or update the user font once with `sh ~/.config/night-signal/install.sh`.
Restart the bars with `~/.config/polybar/launch.sh`. No sudo required.

Sigil 1.3 preserves all 31 codepoints from 1.2. It uses straight stems, chamfered corners and even stroke weights to harmonize with Share Tech Mono. The font lives alongside its editable sources and SVGs. The palette is shared via Polybar's include-file.

The top bar retains date and Spotify metadata. Click the date to switch views; click Spotify to play/pause, right click or scroll to skip. This uses playerctl and no longer requires the old Spotify submodule. The submodule itself remains untouched. The bottom bar retains workspace navigation, battery, per-core CPU utilization, Bluetooth, network, VPN, volume and the power menu. The battery script displays total remaining capacity with a mint bolt whenever an external power supply reports online, even at full charge. Font slot 2 is Sigil.

Dependencies already expected on this desktop: polybar, xrandr, playerctl, bluetoothctl, nordvpn, pavucontrol, fontconfig, standard shell and coreutils. Missing optional services display inactive or empty status. Test the new bars on your own X11 session; the compositor's blur and roundness will be refined separately. For a rollback, switch to main and relaunch Polybar.

The source font can be rebuilt with Python and fontTools via build.py. Existing installations of the exact original v1.0, v1.1 or v1.2 font are backed up before upgrading; unknown files are left untouched.

## NordVPN indicator

The bottom bar runs one long-lived Python 3 process per monitor. See
`vpn.py`, `palette.ini` and the `vpn-nord` section of `../polybar/config`.
Left-click runs `python3 ~/.config/night-signal/vpn.py toggle`. Right-click
is intentionally unbound for a future information display. Ivanti is separate.

- The toggle checks fresh CLI status and ignores unknown or busy states.
  A nonblocking file lock prevents overlapping commands across monitors.
- Each watcher polls `nordvpn status` once a second. The first stable status
  sets the baseline silently. Confirmed changes send one Dunst notice across
  monitors via `dunstify`. The shared stack tag replaces the previous VPN
  routine notice. Confirmations use low urgency. Unexpected losses use a separate
  critical notice so reconnecting does not erase the alert. Location, server and protocol appear when available. IPs are omitted.
- Cyan means in progress. Mint for seven seconds becomes active violet.
  Gold for seven seconds becomes inactive violet. Pink indicates unavailable
  status, a failed command, or loss of a previously connected tunnel. Only the
  toggle records intent, so terminal disconnects can also trigger pink.
- The latest request, monotonic timestamp and result live in
  `$XDG_RUNTIME_DIR/night-signal-nordvpn`. Sibling lock files coordinate
  clicks and notification ownership. These files are session-local.
- To inspect without changing connectivity, compare `nordvpn status` with
  `python3 ~/.config/night-signal/vpn.py`. The latter streams markup until
  Ctrl+C. Reload bars with `polybar-msg cmd restart` after editing.
  For offline tests, use a temporary XDG_RUNTIME_DIR and put mock nordvpn
  and dunstify executables first in PATH. Toggle changes the active VPN connection during a live
  work session. The future HUD can reuse snapshot() for read-only details.
