"""Night Signal NordVPN indicator for Polybar.

python3 vpn.py         Stream Sigil icon markup to one bottom bar per monitor.
python3 vpn.py toggle  Left-click. Read fresh status under a shared lock, then
                       connect or disconnect only from a known stable state.

Click processes atomically publish intent/results in XDG_RUNTIME_DIR. Each
watcher reads those events for immediate color feedback, but trusts the CLI
for the actual tunnel state. One watcher holds the notification lock. This
avoids duplicate Dunst messages across monitors. No IPs or credentials are
stored. Restarting the bar establishes a silent baseline.

A disconnect outside this toggle (including a terminal command) is
indistinguishable from a lost tunnel. Treat it as unexpected until reconnected.
Right-click is reserved for the future HUD. It can reuse snapshot() read-only.
"""
import configparser
import fcntl
from html import escape
import os
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic, sleep

runtime = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
event = runtime / "night-signal-nordvpn"
targets = {"connect": "Connected", "disconnect": "Disconnected"}


def publish(action, result):
    temp = event.with_suffix(".tmp")
    temp.write_text(f"{monotonic()} {action} {result}")
    temp.replace(event)


def toggle():
    # Serialize requests across all monitors, including rapid double clicks.
    with event.with_suffix(".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        state, _ = snapshot()
        action = {"Connected": "disconnect", "Disconnected": "connect"}.get(state)
        if not action:
            return  # Already transitioning or unable to establish current state.
        publish(action, "pending")
        try:
            result = subprocess.run(["nordvpn", action], timeout=90)
            ok = result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            ok = False
        publish(action, "done" if ok else "failed")


def snapshot():
    """Return (state, fields). Missing status is unknown, never disconnected."""
    try:
        result = subprocess.run(["nordvpn", "status"], capture_output=True,
                                timeout=3, text=True, env=dict(os.environ, LC_ALL="C"))
    except (OSError, subprocess.TimeoutExpired):
        return None, {}
    match = re.search(r"Status:\s*(Connected|Disconnected|Connecting|Disconnecting)\b",
                      result.stdout)
    fields = {}
    for line in result.stdout.splitlines():
        key, sep, value = line.partition(":")
        if sep and value.strip():
            fields[key.strip()] = value.strip()
    return (match[1] if match and not result.returncode else None), fields


def notify(state, fields, unexpected):
    """Use only location, server and protocol. Avoid leaking IPs in history."""
    if state == "Connected":
        location = ", ".join(filter(None, (fields.get("City"), fields.get("Country"))))
        server = fields.get("Hostname") or fields.get("Server")
        protocol = fields.get("Current technology") or fields.get("Protocol")
        body = " · ".join(filter(None, (location, server, protocol))) or "VPN tunnel established."
        title = "Connected"
    else:
        title = "Disconnected" if not unexpected else "Connection lost"
        body = "NordVPN is no longer carrying your traffic."
    icon = Path(__file__).resolve().parent / "notifications" / (
        "shield-critical.png" if unexpected else "shield-normal.png")
    try:
        subprocess.run(["dunstify", "-a", "Night Signal", "-u", "critical" if unexpected else "low",
                        "-i", str(icon),
                        "-h", "string:x-dunst-stack-tag:night-signal-nordvpn" + ("-loss" if unexpected else ""),
                        "NordVPN · " + title, escape(body)], timeout=3, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"NordVPN notification failed: {exc}", file=sys.stderr)


def notification_owner(lock):
    """Retry on each change so a remaining monitor can take over."""
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


class Indicator:
    """Track stable states separately from pending commands and CLI errors.

    Cyan while busy. Allow four seconds for a successful command to settle.
    Seven seconds of mint/gold confirm a change, then violet/inactive.
    Pink flags failed requests, unknown status or an unexpected disconnect.
    """
    def __init__(self):
        self.last = self.target = self.error = None
        self.deadline = self.flash = 0

    def request(self, action, result, now):
        self.target = targets[action]
        self.deadline = now + (91 if result == "pending" else 4)
        self.error = None
        self.flash = 0
        if result == "failed":
            self.error, self.target = self.target, None

    def color(self, state, now):
        if state is None:
            return "critical"
        if self.target and now >= self.deadline and state != self.target:
            self.error, self.target = self.target, None
        if state in ("Connecting", "Disconnecting"):
            return "critical" if self.error else "unread"
        if self.target and state != self.target:
            return "unread"

        if state != self.last:
            self.flash = 0
            if self.last or self.target:
                if state == "Disconnected" and self.target != state:
                    # No local disconnect request. Keep warning until acknowledged.
                    self.error = "Connected"
                else:
                    self.flash = now + 7
            self.last = state
        self.target = None
        if self.error == state:
            self.error = None
        if self.error:
            return "critical"
        if self.flash and now < self.flash:
            return "success" if state == "Connected" else "warning"
        return "focused" if state == "Connected" else "inactive"


def watch(lock):
    """Poll NordVPN once a second and check for local clicks every 100 ms."""
    palette = configparser.ConfigParser()
    palette.read(Path(__file__).with_name("palette.ini"))
    colors = palette["colors"]
    indicator = Indicator()
    previous = seen = state = None
    poll = pending = 0
    started = monotonic()
    while True:
        try:
            message = event.read_text()
        except FileNotFoundError:
            message = ""
        if message and message != seen:
            seen = message
            stamp, action, result = message.split()
            stamp = float(stamp)
            if stamp >= started or (result == "pending" and monotonic() - stamp < 91):
                pending = stamp + 91 if result == "pending" else 0
                indicator.request(action, result, stamp)
                poll = 0
        if monotonic() < pending:
            color = "unread"
        else:
            if monotonic() >= poll:
                state, fields = snapshot()
                # A click may have started while the CLI was running.
                if event.exists() and event.read_text() != seen:
                    continue
                poll = monotonic() + 1
            before = indicator.last
            color = indicator.color(state, monotonic())
            if before and indicator.last != before and notification_owner(lock):
                notify(indicator.last, fields, color == "critical")
        if color != previous:
            print(f"%{{F{colors[color]}}}%{{T2}}%{{T-}}%{{F-}}", flush=True)
            previous = color
        sleep(0.1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with event.with_suffix(".notify-lock").open("a") as lock:
            watch(lock)
    elif sys.argv[1:] == ["toggle"]:
        toggle()
    else:
        sys.exit("Usage: vpn.py [toggle]")
