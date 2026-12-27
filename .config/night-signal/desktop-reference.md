# Night Signal — Violet Tide

Snapshot from 2026-12-26. Recheck live state before changing anything.

Arch Linux, X11, i3, Zsh. One active primary display eDP-1 at 1920×1080. Xresources specifies 96 DPI. Verified i3, Picom, Dunst, Kitty, two Polybar processes and an active battery-watch.timer.

## Working with dotfiles

The user backs up configurations with `dotfiles` and pushes them to GitHub via `origin`. For new configuration files, check whether Git tracks them and flag any missing from the backup. Review paths and diffs for secrets or machine-specific data before staging. Push only when requested.

The Zsh alias `dotfiles` uses the bare Git repository at ~/.dotfiles with home as its work tree. In noninteractive shells use
`git --git-dir="$HOME/.dotfiles" --work-tree="$HOME" status -sb -uno` from home.
Branch at discovery was night-signal tracking origin/night-signal. Check current diffs and preserve unrelated work.

## Theme and components

Paths below are relative to ~/.config unless marked otherwise.

- night-signal/palette.ini feeds Polybar directly. i3, Dunst, Rofi and Kitty define colors locally. Coordinate edits across them. Normal #C2A6E8, focus #D493EB, success #7EAEAC, unread #71E1F4, warning #FFCA7A, critical #FF0F6B. Polybar uses AARRGGBB while Rofi and Dunst use RRGGBBAA.
- picom/picom.conf uses GLX and selective dual_kawase blur at strength 4. Apps set their own background opacity. Polybar draws its own corners.
- i3/config starts Picom and ~/.fehbg and runs polybar/launch.sh on startup and reload. Borders are 1 px. Check vertical gaps when changing bar height.
- polybar/launch.sh replaces the user's bars with top and bottom instances per connected output. polybar/config defines both at 32 px. Top shows date and Spotify. Bottom combines power, battery, CPU, workspaces, connectivity and volume. See night-signal/{status,battery}.sh, night-signal/vpn.py and README.md in that directory for scripts and custom Sigil font sources. Share Tech Mono and Night Signal Sigil resolve through fontconfig.
- rofi/config.rasi loads rofi/night-signal.rasi. Fuzzy matching, icons, Share Tech Mono 13.
- kitty/kitty.conf uses MesloLGS NF 9.5, 50% background opacity, 6 pt padding and an underline cursor.
- dunst/dunstrc follows keyboard focus, top right, sorted by urgency, offset (16, 46), width 370, limit 5. Low and normal expire after 10 seconds. Critical persists. Brave critical messages are downgraded. Fallback icons live in night-signal/notifications/. Battery warnings use dunst/dunstrc.d/90-battery-watch.conf and systemd/user/battery-watch.{timer,service} running ~/.local/bin/battery-watch.

## Keyboard workflow

Super+Return opens Kitty, Super+Space opens apps, Super+Tab switches windows and Super+Escape locks. i3 follows new normal windows for Kitty (1), Brave, Google Chrome, Firefox, Chromium and GNOME Web (2), VS Code and Zed (3) and Spotify (10, Super+0). J/K/I/L focus left/down/up/right. Shift moves windows. Super+R resizes and Super+Shift+M moves floating windows. Super+P copies a region, Super+Shift+P copies the screen and Ctrl+Shift+4 saves a region to ~/Pictures/Screenshots.

Validate i3 with `i3 -C -c ~/.config/i3/config`. Super+Shift+C reloads i3 and relaunches bars. Super+Shift+R restarts i3. A live notification test uses `dunstify -p "Dunst test" "Hello"` and needs desktop session access.
