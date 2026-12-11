# Codex Dial: 7-day build-in-public plan (drafts)

Drafts for review. Nothing here has been posted. Every claim comes from the repo README/CHANGELOG. Main posts are under 280 characters unless marked as a thread. Replace `[link]` with the Article or repo URL when posting.

Repo: github.com/Gerritbandison/codex-dial

---

## Day 1 (Mon): Article launch

**Format:** Long-form X Article + build-in-public launch post (quote or link the Article)

**Post:**
```
I turned the volume dial on my Corsair K70 CORE TKL into a reasoning-effort knob for Codex on Linux.

Clockwise = more reasoning. Counterclockwise = faster. Ctrl+turn = volume again.

No binary patches, no firmware mods, no API keys. Full write-up:
[link]
```

**Media:** A 10–15s phone video of a hand turning the dial while the native effort slider in the Codex app steps through levels. Then Ctrl+turn showing the KDE volume OSD.

**Why this works:** The Article carries the depth (Articles get the most reach). The video proves in seconds that the thing exists and works.

---

## Day 2 (Tue): "How I built it" teardown thread

**Format:** Teardown thread (8 tweets)

**1/**
```
How I made a keyboard dial control Codex reasoning effort on Linux without touching the app, the firmware, or an API.

Python, evdev/uinput, a systemd user service, and the app's own shortcuts. 🧵
```

**2/**
```
The input side: the listener exclusively grabs one keyboard interface (Corsair receiver 1b1c:2b00, /input3) and forwards everything through a uinput virtual keyboard.

Normal keys and LEDs pass through. Only the dial gets rerouted.
```

**3/**
```
The output side is the app's own command config. The installer merges two bindings into ~/.codex/keybindings.json:

Ctrl+Shift+F11 → increase reasoning effort
Ctrl+Shift+F12 → decrease

It keeps your existing shortcuts and stops on a conflict instead of overwriting.
```

**4/**
```
Focus matching: the dial only changes meaning when the ChatGPT/Codex window is focused, matched by X11/XWayland window class + owning executable.

Unknown window = normal volume dial. If it can't tell, it falls back to volume.
```

**5/**
```
Regular ChatGPT chats don't register the Codex effort shortcuts, so a small visual adapter finds the native composer icons and clicks the effort button.

Local in-memory image matching only. No OCR, nothing written to disk or uploaded, and the physical pointer never moves.
```

**6/**
```
Encoders are noisy. Spin fast and you get a burst of events.

Repeats are suppressed and actions are capped at one per 120 ms. Press/release stays paired even if focus or modifiers change mid-gesture, so no stuck keys.
```

**7/**
```
Permissions: instead of adding myself to the whole `input` group, the repo ships udev rules scoped to just this receiver.

The listener never logs typed characters and makes no network connections.
```

**8/**
```
unittest suite covers routing, modifiers, focus changes, throttling, shortcut conflicts, install/uninstall. CI on Python 3.10, 3.12, 3.14.

MIT. Tested on Nobara KDE.
github.com/Gerritbandison/codex-dial
```

**Media:** Tweet 2: output of `python3 install.py --check`. Tweet 3: screenshot of the two bindings in Settings → Keyboard shortcuts (search "reasoning"). Tweet 6: snippet of `journalctl --user -u codex-dial` showing dial actions (check that nothing sensitive is in frame). Tweet 8: green GitHub Actions matrix.

**Why this works:** A real teardown with specifics no one else could post. It reads as a reference people bookmark, not bait.

---

## Day 3 (Wed): Privacy design post

**Format:** Build-in-public post

**Post:**
```
Anything that reads your keyboard should be boring and auditable.

Codex Dial:
- never logs typed characters
- makes no network connections
- matches icons in memory, no screenshots saved
- udev access scoped to one receiver, not the input group

Source is MIT. Read it.
```

**Media:** Screenshot of the `packaging/70-codex-dial.rules` file, or of the README "Implementation" section.

**Why this works:** "A program that reads your keyboard" sets off alarms for good reason. Answering that up front builds trust and gets people to look at the code.

---

## Day 4 (Thu): Short demo video

**Format:** Short demo video idea

**Post:**
```
Same dial, three jobs:

→ Codex focused: turn for reasoning effort
→ Any other window: normal volume
→ Hold Ctrl anywhere: volume ±2%, press to mute

Context comes from the focused window class + executable on XWayland.
```

**Media:** 20–30s screen recording plus a hand cam (or a split screen): turn the dial in Codex (slider moves), alt-tab to a terminal (volume OSD), hold Ctrl in Codex (volume OSD, no effort change), press the dial (slider opens/closes).

**Why this works:** Seeing the context switching is what makes the design click. Video is the strongest format for build-in-public posts.

---

## Day 5 (Fri): Honest-limits post

**Format:** Build-in-public post

**Post:**
```
What Codex Dial does NOT do:

- not an official API; it's a visual adapter
- unusual theme/zoom/layout can make it no-op (keyboard shortcuts still work)
- no native Wayland windows, browsers, Windows, or macOS
- tested on one Corsair receiver

The limits are part of the docs.
```

**Media:** Screenshot of the README "Compatibility" section.

**Why this works:** Being upfront about limits sets it apart from hype posts. It also draws useful replies from people with other hardware or desktops.

---

## Day 6 (Sat): Tool review / stack commentary

**Format:** Tool review

**Post:**
```
Underrated Linux stack for hardware hacks:

evdev to read the device
uinput to forward a virtual keyboard
wpctl (WirePlumber) for volume
systemd --user so it starts with your session

That's all Codex Dial is. No root daemon, no app patches.
```

**Media:** A screenshot of `systemctl --user status codex-dial` showing it active (check the frame for private info first).

**Why this works:** Useful on its own to any Linux tinkerer, even without the keyboard. It positions the project as an example of a reusable pattern.

---

## Day 7 (Sun): Timely commentary

**Format:** Timely commentary

**Post:**
```
Reasoning effort is now a per-message cost/latency/quality call, and I make it many times a session.

Settings you change that often belong on a physical control, not two clicks deep. Put it on a dial and it turns into a reflex.

How I did it on Linux: [link]
```

**Media:** A clean photo of the K70 CORE TKL dial next to a monitor showing the effort slider.

**Why this works:** It ties the project to a broader point about how people use AI coding tools. That's shareable on its own and points back to the Article.

---

## Daily reply habits (toward 500 verified followers)

- **20–30 min a day of replies, not posts.** Reply to bigger accounts in Linux, home lab, SDR, and AI dev tools with something specific: a command, a gotcha, a config. Skip "great post."
- **Reply with artifacts.** When someone asks about evdev, uinput, udev scoping, systemd user services, or Codex/Cursor workflows, answer with a snippet or a screenshot, then link the repo only if it's relevant.
- **Answer every reply on your own posts within a few hours,** especially in the first hour after posting.
- **Pick 10–15 accounts in your niche** (Nobara/KDE, Proxmox/home lab, SDR, AI dev tooling) and show up in their threads consistently.
- **Turn good questions into posts.** If someone asks "will this work on Wayland/Bluetooth/my keyboard?", answer honestly and use it as tomorrow's build-in-public update.
- **No engagement bait, no follow-for-follow.** Real artifacts and accurate claims grow the right followers.
