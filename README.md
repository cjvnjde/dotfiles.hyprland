# Hyprland

Minimal Hyprland setup. Linked to `~/.config/hypr` by `setup.sh`.

| File | What it does |
|---|---|
| `hyprland.lua` | Monitors, autostart, look, input, key bindings |
| `hypridle.conf` | Lock after 5 min, screen off after 5.5 min, suspend after 30 min |
| `hyprlock.conf` | Lock screen: clock and password field |
| `local.lua` | Optional per-machine overrides (git-ignored) |

## Appearance

Windows use 2px borders: muted lavender (`#8b91bf`) when focused and dark
Catppuccin surface (`#313244`) otherwise. Scratchpads and Quake consoles remain
borderless.

## Keys

| Key | Action |
|---|---|
| `Super+Return` | Terminal (ghostty) |
| `Super+Space` | App launcher (`qs ipc call launcher toggle`) |
| `Super+Shift+F` | File manager (Nautilus) |
| `Super+Shift+B` | Default browser |
| `Super+C` / `Super+V` | Copy / paste in any app (sends Ctrl+Shift+C/V to terminals) |
| `Super+T` | Toggle floating |
| `Super+W` | Close window |
| `Super+M` | Toggle default microphone mute |
| `Super+F10` | Forward to OBS: start/stop recording |
| `Super+F11` | Forward to OBS: pause/resume recording |
| `Super+H/J/K/L` | Focus left/down/up/right |
| `Super+Shift+H/J/K/L` | Move window |
| `Super+1..0` | Go to workspace 1-10 |
| `Super+Shift+1..0` | Move window to workspace 1-10 |
| `Super+Shift+Alt+1..0` | Move window to workspace 1-10 without following |
| `Super+F` | Toggle fullscreen |
| `Super+I` | Toggle split direction |
| `Super+A` | Dwindle layout for the current regular workspace |
| `Super+O` | Scrolling layout for the current regular workspace |
| `Super+E` | Master layout for the current regular workspace |
| `Super+D` | Toggle window group (tabs) |
| `Super+drag` | Move (left) / resize (right) |
| `Print` | Freeze, select a region, then silently save and copy; Escape cancels |
| `Shift+Print` | Freeze, select a region, then annotate in Satty; copying silently saves too |
| `Left Alt` held, then `Right Alt` | Next keyboard layout (`us,ru`) |
| `Right Alt` held, then `Left Alt` | Previous keyboard layout |
| `F13` / `code:191` (K2 Pro switch to Dvorak) | Select English US on all keyboards; works with modifiers held and on the lock screen |
| `F14` / `code:192` (K2 Pro switch to QWERTY) | Select Russian on all keyboards; works with modifiers held and on the lock screen |

Layout selection uses the adjacent Dvorak home-row keys `A/O/E`. Each regular
workspace can use a different layout; config reload resets selections to Dwindle.

The custom K2 Pro firmware sends F13 when its side switch moves to Dvorak,
and F14 when it moves to QWERTY. These select US and Russian, respectively,
rather than toggling languages. Keep `input.kb_layout` ordered `us,ru`,
since the bindings select indices 0 and 1.
The bindings use physical XKB keycodes 191/192 (Linux evdev codes 183/184),
not `F13`/`F14` keysyms: the default XKB map names these keys
`XF86Tools`/`XF86Launch5`. Keysym bindings miss the notifications and let
them reach the focused application.
Notifications are not replayed after login or reconnect; flip away from
your desired position and back if the desktop missed the change.

## OBS recording shortcuts

In OBS **Settings → Hotkeys**, assign `Super+F10` to both Start Recording and
Stop Recording, and `Super+F11` to both Pause Recording and Unpause Recording.
Use **Never disable hotkeys** under **Settings → Advanced → Hotkeys**. Hyprland
forwards these keys to the native Wayland OBS window (`com.obsproject.Studio`),
including when another workspace is focused. OBS must be running.

## Browser picture-in-picture

Firefox and Zen picture-in-picture video windows float above tiled windows and
are pinned across workspaces on their monitor. They open at 640 × 360; use
`Super+right-drag` to resize them. Normal browser windows are unaffected.

## Steam Deck Remote Play (opt-in)

`steam-deck-display.py` switches the already-shared monitor to **1280×800 (16:10)**
when Steam starts a stream to a client named `steamdeck`. It restores the previous
mode when streaming ends or Steam exits. This changes the physical monitor too;
it does not add a virtual display or change the video codec.

1. On the Linux host, start Steam with `-pipewire` and share the **whole monitor**.
   For persistent menu launches on Arch, generate the per-user launcher below.
   If you already customized it, add `-pipewire` after `/usr/bin/steam` on each
   `Exec=` line instead. Fully exit and reopen Steam for it to take effect.

   ```sh
   dest="${XDG_DATA_HOME:-$HOME/.local/share}/applications/steam.desktop"
   mkdir -p "$(dirname "$dest")"
   (set -C; sed 's|^Exec=/usr/bin/steam |Exec=/usr/bin/steam -pipewire |' /usr/share/applications/steam.desktop > "$dest")
   ```

2. Run `hyprctl monitors` and find a supported `1280x800` mode on that monitor.
   Add this hook to the ignored `local.lua`, replacing the example connector and
   refresh rate with the exact values from the mode list (without `Hz`):

   ```lua
   hl.on('hyprland.start', function()
       hl.exec_cmd('env STEAM_DECK_OUTPUT=DP-1 STEAM_DECK_HZ=59.81 /usr/bin/python3 "$HOME/.config/hypr/steam-deck-display.py"')
   end)
   ```

   The watcher starts at the next Hyprland login. To use it immediately, run the
   `env …` command from the hook in a terminal before connecting the Deck.
   It uses native Steam's `~/.steam/root/logs/streaming_log.txt`, GNU `tail`
   and Linux Python 3.9+ (`os.pidfd_open`).

## Scratchpads

`Super+S` and `Super+N` toggle independent scratchpads. `Super+Alt+S/N` moves
the focused window into one without following it. Windows opened in or moved
into either scratchpad float by default; `Super+T` can still toggle floating.
Switching regular workspaces hides the scratchpad without closing its apps.

## Quake consoles

`Super+grave` toggles the terminal console; `Super+apostrophe` toggles the agent
console. Switching regular workspaces hides the console without stopping its
shell or agent. New windows that would land in a console are sent to the regular
workspace underneath it; if the new window takes focus, the console hides.
Moving the pointer outside leaves the console open. A left, right, or middle
click outside it—including on another monitor—hides it without consuming the
click. Scratchpads are unaffected by outside clicks.

## Screenshots

Requires `hyprshot`, `hyprpicker`, `grim`, `slurp`, `wl-clipboard`, and `satty`.

Both shortcuts use Hyprshot's `--freeze` mode: hyprpicker preserves the visible
screen before slurp takes focus, keeping browser popovers and hover states in
the capture. The wrapper drains the complete PNG stream before copying it or
opening Satty; Hyprshot itself can return while its capture process is still
writing.

`Print` silently saves the selected region to `~/Pictures/Screenshots` and copies
it to the clipboard. `Shift+Print` opens it in Satty fullscreen for drawing,
arrows, text, highlighting, and cropping. Press `Enter` or `Ctrl+C` to copy the
annotated result, automatically save it to the same folder, and close. No save
dialog or notification appears. `Ctrl+Shift+S` remains available for a manual
Save As.

The folder is created automatically; PNG filenames include the capture date
and time with nanoseconds to avoid overwrites. `Escape` cancels without saving
or changing the clipboard. Cancelling region selection does not open Satty.
Temporary captures are removed when the command finishes.

## Setup

```bash
bash hyprland/setup.sh enable
```
