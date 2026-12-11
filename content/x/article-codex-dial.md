# I turned my keyboard's volume dial into a reasoning-effort knob for Codex on Linux

*Draft X Article — Gerrit Bandison. Repo: github.com/Gerritbandison/codex-dial (MIT).*

---

When I'm coding with Codex, reasoning effort is the setting I touch most. A quick rename or a "what does this flag do" question doesn't need deep reasoning; a gnarly refactor or a bug that crosses three files does. So I'd go back and forth all day: open the effort control, move it, ask, move it back.

It's a small action, but it's constant, and it pulls my hand off the keyboard and my eyes off the code.

My keyboard is a Corsair K70 CORE TKL. It has a rotary dial in the top corner that I mostly used for volume. Effort is a one-dimensional "more or less" setting. A dial is a one-dimensional "more or less" input. That was the whole idea.

So I built **Codex Dial**: turn the dial clockwise for higher reasoning effort, counterclockwise for lower. Hold Ctrl and the same dial goes back to being a volume knob.

## What it does

With the ChatGPT/Codex desktop app focused:

| Gesture | ChatGPT/Codex focused | Everything else |
| --- | --- | --- |
| Clockwise | Higher reasoning effort | Volume up |
| Counterclockwise | Lower reasoning effort | Volume down |
| Dial press | Toggle the native effort slider | Mute/unmute |
| Ctrl + rotate | Volume ±2% | Volume ±2% |
| Ctrl + press | Mute/unmute | Mute/unmute |

In any other window the dial behaves like a normal volume dial. It only changes meaning when the app is focused.

The dial follows whatever choices the app's own slider shows. Available levels depend on the selected model, and the change applies to your next message, not to a response that's already generating.

## The constraints I set

I gave myself rules up front, mostly so I could trust it on my own machine:

- **No app binary patches.**
- **No firmware modifications** to the keyboard.
- **No browser extensions.**
- **No API keys.**

Everything goes through things the app and the OS already expose: the app's native keyboard-command config, its native effort slider, and standard Linux input plumbing.

It's built and physically tested on **Nobara KDE** with a **Corsair SLIPSTREAM wireless receiver** (USB ID `1b1c:2b00`, keyboard interface `/input3`), with the ChatGPT app running through XWayland.

## How it works

The stack is plain: Python 3.10+, `evdev`/`uinput`, a systemd user service, WirePlumber (`wpctl`) for volume, and X11/XWayland for window focus.

**1. Read the dial, forward everything else.** The listener exclusively reads the calibrated keyboard interface and forwards input through a virtual keyboard created with `uinput`. Ordinary keys and LED feedback pass through. Dial events get routed based on what's focused and which modifiers are held.

**2. Use the app's own commands.** The app supports configurable keyboard shortcuts for increasing and decreasing reasoning effort. The installer merges two bindings into `~/.codex/keybindings.json` (or `$CODEX_HOME`): Ctrl+Shift+F11 for increase and Ctrl+Shift+F12 for decrease. In Codex tasks, turning the dial sends those.

**3. Handle chats that don't have the shortcuts.** Regular ChatGPT chats don't register the Codex effort shortcuts. So the dial drives the native effort slider directly.

## The hard parts

### Focus matching

The dial has to know "is the ChatGPT/Codex app focused right now?" without guessing. It matches on the X11/XWayland window class **plus** the owning executable. Unknown windows keep normal volume behavior. If the matcher isn't sure, the result is just a volume knob, not a misfire.

Gestures can also straddle a focus change. You press the dial in one window, the focus moves, then you release. Presses and releases are paired even when focus or modifiers change mid-gesture, so a key never gets stuck down.

### The visual effort-slider adapter

This was the hardest part to get right, and the one I'm most upfront about.

To open the native effort slider, the adapter finds the actual microphone/chevron/send-control icon group in the bottom composer using **local, in-memory image matching**, then sends a click to the effort button without moving the physical pointer. It doesn't use guessed window coordinates. It never sends Enter, never navigates a model list, and doesn't use OCR. It also detects an already-open slider, so repeated turns don't toggle it closed.

Matching runs only during dial use, normally every half-second. **No screenshots or recognized text are written, logged, or uploaded.**

An earlier version tried a click → browse models → Enter workflow for model selection. I removed it. Anything that can press Enter in a chat box near your code is a liability, and the narrow version (open the effort slider, nothing more) is the one worth trusting.

### Scoping device permissions

Reading a physical keyboard and injecting input needs real permissions. The lazy fix is adding your user to the `input` group, which gives you every input device on the box. Instead, the repo ships udev rules scoped to **just this receiver**:

```bash
sudo modprobe uinput
sudo install -m 644 packaging/70-codex-dial.rules /etc/udev/rules.d/70-codex-dial.rules
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=input
sudo udevadm trigger --subsystem-match=misc
python3 install.py --check
```

The point stands either way: software that can read your keyboard and inject input should be code you trust. That's why the privacy rules below are written into the design and not tacked on later.

### Privacy by construction

- Typed characters are **never logged**. Only connection status and requested dial actions are.
- The listener makes **no network connections**.
- Bug reports should include USB ID, connection type, session, app build, and service logs, **not** raw keyboard-event recordings.

### Throttling

Rotary encoders are noisy. Spin fast and you get a burst of events. Repeated events are suppressed and actions are capped at **one per 120 ms**, so a fast flick doesn't overshoot the slider.

### systemd and the boring reliability work

It runs as a systemd **user** service that starts with the graphical session. The listener waits for held keys to be released before attaching, handles input resynchronization and reconnects (wireless receivers drop), and releases forwarded keys when stopping.

```bash
systemctl --user status codex-dial
journalctl --user -u codex-dial -n 30 --no-pager
```

## Testing

There's a full `unittest` suite: gesture routing, modifiers, focus changes, held-key releases, throttling, shortcut conflicts, repeat installation, isolated file installation, and shortcut removal. Tests don't capture the real keyboard or touch your actual app settings. CI runs on **Python 3.10, 3.12, and 3.14**.

Hardware validation covered the rest: real virtual-device forwarding, visible effort changes in the app, and audio changes with restoration.

## Honest limits

- **It's a visual adapter, not an official app API.** The icon matching was verified at the default app scale and dark appearance. A different theme, zoom, icon layout, hidden composer, or multiple matching composers can make the slider adapter do nothing. When that happens, the keyboard effort shortcuts still work.
- **Tested on one receiver.** Other Corsair USB IDs, wired/Bluetooth connections, and dial modes need separate calibration.
- **Not supported by the focus adapter:** native Wayland app windows, browsers showing chatgpt.com, Windows, or macOS.
- It doesn't toggle Fast mode or change service tiers.

A tool that does a no-op in edge cases and falls back to normal volume behavior is one I'm comfortable leaving on all day.

## Install it

If you have the hardware, on Fedora/Nobara:

```bash
sudo dnf install git python3 python3-evdev python3-xlib python3-numpy python3-pillow wireplumber
git clone https://github.com/Gerritbandison/codex-dial.git
cd codex-dial
python3 install.py --check
python3 install.py
```

Run the installer as your normal desktop user, **not with sudo**. It checks prerequisites, preserves existing shortcuts, saves your original keymap, and stops rather than silently overwriting a conflicting shortcut.

After installing, open **Settings → Keyboard shortcuts**, search "reasoning," and confirm the two bindings. The app can cache externally edited shortcuts.

Different receiver? The listener has explicit selectors:

```bash
python3 dial_daemon.py --help
python3 dial_daemon.py --vendor 0x1b1c --product 0x2b00 --phys-suffix /input3
```

Event numbers like `event20` aren't stable, so they're never hardcoded.

To back out:

```bash
systemctl --user disable --now codex-dial
python3 ~/.local/share/codex-dial/uninstall.py
```

Uninstall removes only the shortcuts the installer added.

## Why I built it this way

AI dev tools now have a lot of settings, and the ones you change most should be the easiest to reach. Reasoning effort is a good case: it's a cost/latency/quality tradeoff you make many times an hour. Putting it on a physical control makes it a reflex.

The method matters too. You can wire hardware into the tools you use every day without patching binaries, flashing firmware, or handing your keystrokes to anything, as long as you stay with documented surfaces, scope permissions tightly, and say plainly what's fragile.

The code is MIT licensed: **github.com/Gerritbandison/codex-dial**. If you run it on different Corsair hardware or a different desktop, open an issue with your USB ID, connection type, session, and app build.
