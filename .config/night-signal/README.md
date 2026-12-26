# Night Signal — Violet Tide

Install or update the user font once with `sh ~/.config/night-signal/install.sh`.
Restart the bars with `~/.config/polybar/launch.sh`. No sudo required.

Sigil 1.3 preserves all 31 codepoints from 1.2. It uses straight stems, chamfered corners and even stroke weights to harmonize with Share Tech Mono. The font lives alongside its editable sources and SVGs. The palette is shared via Polybar's include-file. Other apps will be themed in subsequent commits.

The top bar retains date and Spotify metadata. Click the date to switch views; click Spotify to play/pause, right click or scroll to skip. This uses playerctl and no longer requires the old Spotify submodule. The submodule itself remains untouched. The bottom bar retains workspace navigation, battery, per-core CPU utilization, Bluetooth, network, VPN, volume and the power menu. The battery script displays total remaining capacity with a mint bolt whenever an external power supply reports online, even at full charge. Font slot 2 is Sigil.

Dependencies already expected on this desktop: polybar, xrandr, playerctl, bluetoothctl, nordvpn, pavucontrol, fontconfig, standard shell and coreutils. Missing optional services display inactive or empty status. Test the new bars on your own X11 session; the compositor's blur and roundness will be refined separately. For a rollback, switch to main and relaunch Polybar.

The source font can be rebuilt with Python and fontTools via build.py. Existing installations of the exact original v1.0, v1.1 or v1.2 font are backed up before upgrading; unknown files are left untouched.
