# AJAZZ AKS068: a Mac + Claude profile, written straight to the keyboard

The AJAZZ AKS068 (68-key, knob, "VIA/QMK programmable") ships with AJAZZ's own firmware that only *emulates* part of the VIA protocol. The VIA app can't load it on macOS. This repo is a small Python tool that talks to the keyboard directly, plus the profile we built with it: Mac modifier order, a knob that scrolls, and three keys set up for chatting with Claude (dictate, send, line break).

Everything is stored on the keyboard itself. No driver or background app is needed once it's written.

## The profile

| Control | Does | With Fn held |
|---|---|---|
| Bottom-left modifiers | Ctrl · Option · Cmd (Mac order) | |
| Right of the spacebar | Cmd · Fn · Ctrl | |
| Knob turn | Scroll | Volume |
| Knob press | Mute | |
| Number row | Numbers | F1–F12 |
| Backspace | Backspace | Forward Delete |
| Knob column, top | Delete | Side-light mode |
| Knob column, middle | **F18**, set as Claude Desktop's Quick Write (hold-to-dictate) key | Side-light brightness + |
| Knob column, bottom | **Enter** (send) | Side-light brightness − |
| Main Enter | **Shift+Enter** (line break, so you can't send by accident) | |

Lighting stays stock: Fn + `\` cycles effects, Fn + arrows for brightness/hue, Fn + `;` `'` `[` `]` for saturation and speed, Fn + X / Z for backlight / side light on-off, Fn + V B N M , . for side-light speed, saturation and hue.

Note: the main Enter sends Shift+Enter everywhere, so in a spreadsheet it moves up a cell. Use the knob-column Enter there.

## Use it

```sh
python3 -m pip install hidapi
python3 aks068.py backup my-stock.json          # always first
python3 aks068.py apply profile-mac-claude.json # 11 writes, each read back
python3 aks068.py restore my-stock.json         # undo
```

Then in Claude Desktop: Settings → Desktop app → Quick write → set the hold key to F18.

`keymaps/stock.json` is the factory keymap (all 4 layers) and `keymaps/mac-claude.json` is the result, both as `layer → row → col` keycodes.

## What we found about this firmware

Tested on the wired AKS068, USB `0x320F:0x5055`, raw HID usage page `0xFF60`, which reports VIA protocol v9 with 4 layers of 8×16.

| | Result |
|---|---|
| `0x12` get keymap buffer | works, so use it for all reads |
| `0x05` set one keycode | works and persists, so use it for all writes |
| `0x04` get one keycode | returns stale replies |
| `0x13` set buffer | silently ignored |
| `0x0D` macro buffer size | unsupported, which is what makes the VIA app loop "loading device failed" |
| Modified keycodes, e.g. `LSFT(KC_ENT)` = `0x0228` | work |
| Mouse wheel `0xF9` / `0xFA` (old QMK) | work, which is how the knob scrolls |
| Layer toggles `TG(n)`, old `0x530n` or new `0x526n` | do nothing, so there are no tap toggles in firmware |
| Fn and Right Ctrl keys | hard-wired; remapping their slots has no effect |
| Layers | 0 = Windows base (boot default), 1 = Fn, 2–3 = Mac-mode copies (left stock) |
| AJAZZ custom codes `0x5F8x` | lighting controls on the Fn layer; `0x5F10` is Fn |

macOS swallows F14 and F15 as brightness keys, so use F13 or F16–F19 as test markers or custom keys.

For tap-to-toggle behaviour (F-row lock, knob mode switch), the firmware can't do it; a per-device Karabiner-Elements rule is the way.

## Credit

Built in one sitting on 2026-12-25 by Phil Nacionales ([Secret Menu](https://secretme.nu)) working with Claude. Community VIA definitions that helped map the matrix: [xero/aks068-via](https://github.com/xero/aks068-via) and [vzhny/aks068-via](https://github.com/vzhny/aks068-via).

Use at your own risk; always back up first. MIT licensed.
