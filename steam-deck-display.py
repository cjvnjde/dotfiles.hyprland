#!/usr/bin/python3
"""Follow Steam host session events, not LAN discovery or portal permission requests."""
import fcntl
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys

HOME = Path.home()
INSTANCE = Path(os.environ['XDG_RUNTIME_DIR']) / 'hypr' / os.environ['HYPRLAND_INSTANCE_SIGNATURE']
OUTPUT = os.environ['STEAM_DECK_OUTPUT']  # The output shared in Steam's PipeWire picker.
DECK_MODE = '1280x800@' + os.environ['STEAM_DECK_HZ']
START = re.compile(rb'^\[[^]]+\]\[[\d.]+\] Streaming started to steamdeck at ', re.I)
END = re.compile(rb'^\[[^]]+\]\[[\d.]+\] PipeWire: Deinitializing streaming\s*$')


def set_mode(mode):
    expr = f'hl.monitor({{output={json.dumps(OUTPUT)}, mode={json.dumps(mode)}}})'
    reply = subprocess.check_output(['hyprctl', 'eval', expr], text=True).strip()
    if reply != 'ok':
        raise RuntimeError(reply)
    print(f'{OUTPUT} -> {mode}', flush=True)


def watch(log):
    compositor = (INSTANCE / 'hyprland.lock').read_text().splitlines()[0]
    saved = steam_fd = None
    with selectors.DefaultSelector() as events, subprocess.Popen(
        ['tail', '--pid=' + compositor, '-n0', '-F', str(log)], stdout=subprocess.PIPE
    ) as tail:
        def restore():
            nonlocal saved, steam_fd
            if steam_fd is not None:
                events.unregister(steam_fd)
                os.close(steam_fd)
                steam_fd = None
            if saved is not None:
                set_mode(saved)
                saved = None

        def start():
            nonlocal saved, steam_fd
            if steam_fd is not None:
                return
            mon = next((m for m in json.loads(subprocess.check_output(['hyprctl', '-j', 'monitors']))
                        if m['name'] == OUTPUT), None)
            if not mon or (mon['width'], mon['height']) == (1280, 800):
                return
            if DECK_MODE + 'Hz' not in mon['availableModes']:
                return
            pid = int((HOME / '.steam/steam.pid').read_text())
            steam_fd = os.pidfd_open(pid)  # Restore even if Steam crashes without logging an end.
            events.register(steam_fd, selectors.EVENT_READ, 'exit')
            saved = f"{mon['width']}x{mon['height']}@{mon['refreshRate']:.3f}"
            set_mode(DECK_MODE)

        events.register(tail.stdout, selectors.EVENT_READ, 'log')
        partial = b''
        try:
            while True:
                for key, _ in events.select():
                    if key.data == 'exit':
                        restore()
                        continue
                    data = os.read(key.fd, 65536)
                    if not data:
                        return
                    *lines, partial = (partial + data).split(b'\n')
                    for line in lines:
                        try:
                            if START.match(line):
                                start()
                            elif END.match(line):
                                restore()
                        except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as exc:
                            print(f'Steam Deck display: {exc}', file=sys.stderr, flush=True)
        finally:
            tail.terminate()
            if (INSTANCE / '.socket.sock').exists():
                restore()


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    with (INSTANCE / 'steam-deck-display.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit(0)
        watch(Path(sys.argv[1]) if len(sys.argv) == 2 else HOME / '.steam/root/logs/streaming_log.txt')
