#!/usr/bin/env python3
"""aks068.py - read and write the AJAZZ AKS068 keymap over its VIA-style raw HID interface.

The stock AJAZZ firmware answers only part of the VIA protocol:
  0x12 get-buffer  works  (read keycodes)
  0x05 set-keycode works  (write one key)
  0x04 get-keycode, 0x13 set-buffer, 0x0D macro buffer: ignored or stale
So this tool reads with 0x12 and writes one key at a time with 0x05,
then reads every write back.

Needs: python3 -m pip install hidapi

Usage:
  aks068.py dump [layer]            print a layer (default 0) as hex
  aks068.py backup FILE             save all 4 layers to JSON
  aks068.py restore FILE            write a saved JSON back (only changed keys)
  aks068.py set L R C CODE          set one key, e.g.  set 0 3 13 0x0228
  aks068.py apply PROFILE.json      apply a profile's "writes" list
"""
import json
import sys
import time

import hid

VID, PID, USAGE_PAGE = 0x320F, 0x5055, 0xFF60
LAYERS, ROWS, COLS = 4, 8, 16


def open_kb():
    paths = [d["path"] for d in hid.enumerate(VID, PID) if d["usage_page"] == USAGE_PAGE]
    if not paths:
        sys.exit("AKS068 raw HID interface not found (is it plugged in by USB?)")
    h = hid.device()
    h.open_path(paths[0])
    return h


def cmd(h, *b):
    h.write(bytes([0] + list(b) + [0] * (32 - len(b))))
    time.sleep(0.03)
    return list(h.read(32, 500))


def get(h, layer, row, col):
    off = ((layer * ROWS + row) * COLS + col) * 2
    r = cmd(h, 0x12, off >> 8, off & 0xFF, 2)
    return r[4] << 8 | r[5]


def put(h, layer, row, col, code):
    cmd(h, 0x05, layer, row, col, code >> 8, code & 0xFF)
    got = get(h, layer, row, col)
    if got != code:
        raise RuntimeError(f"L{layer} r{row}c{col}: wrote {code:#06x}, read {got:#06x}")


def read_all(h):
    return {str(L): [[get(h, L, r, c) for c in range(COLS)] for r in range(ROWS)] for L in range(LAYERS)}


def main(a):
    if not a:
        sys.exit(__doc__)
    h = open_kb()
    op = a[0]
    if op == "dump":
        L = int(a[1]) if len(a) > 1 else 0
        for r in range(ROWS):
            print(f"r{r}", " ".join(f"{get(h, L, r, c):04x}" for c in range(COLS)))
    elif op == "backup":
        json.dump(read_all(h), open(a[1], "w"))
        print("saved", a[1])
    elif op == "restore":
        want, n = json.load(open(a[1])), 0
        for L in range(LAYERS):
            for r in range(ROWS):
                for c in range(COLS):
                    v = want[str(L)][r][c]
                    if get(h, L, r, c) != v:
                        put(h, L, r, c, v)
                        n += 1
        print("restored", n, "keys")
    elif op == "set":
        L, r, c = (int(x) for x in a[1:4])
        put(h, L, r, c, int(a[4], 0))
        print("ok")
    elif op == "apply":
        prof = json.load(open(a[1]))
        for w in prof["writes"]:
            put(h, w["layer"], w["row"], w["col"], int(w["code"], 0))
        print("applied", len(prof["writes"]), "writes, all read back OK")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
