# -*- coding: utf-8 -*-
"""Which chip answers each page in every window-latch / U62 state, read on
the board through HARTLINK (docs/20). The facts the U51 dump has to match.

    python tools/hartlink/probe_window.py --port COM17

The window latch is set by any access to $C000-$C00F from A1 (docs/13 3.4):
reading $C002 opens it, reading $C000 closes it. U62 goes on with a $C3xx
access and off with $CE00-$CFFF. Each page is read 8 bytes from its start
and named by comparing with the ROM images (U45 front/back, U46) or called
'other' (floating bus, RAM or U68).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hartlink  # noqa: E402

PAGES = [0xC100, 0xC200, 0xC300, 0xC400, 0xC500, 0xC600, 0xC700, 0xC800, 0xCA00, 0xCC00,
         0xD000, 0xD800, 0xE000, 0xE800, 0xF000, 0xF800]


def name(addr, data, u45, u46):
    off = addr - 0xC000
    if addr < 0xD000 and data == u45[off:off + 8]:
        return 'U45 front'
    if addr >= 0xD000 and addr < 0xE000:
        if data == u45[addr - 0xD000:addr - 0xD000 + 8]:
            return 'U45 front'
        if data == u45[0x1000 + addr - 0xD000:0x1000 + addr - 0xD000 + 8]:
            return 'U45 back'
    if addr >= 0xE000 and data == u46[addr - 0xE000:addr - 0xE000 + 8]:
        return 'U46'
    if addr >= 0xE000 and data == u45[addr - 0xE000:addr - 0xE000 + 8]:
        return 'U45 front'
    return 'other'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', required=True)
    ap.add_argument('--baud', type=int, default=9600)
    args = ap.parse_args()
    import serial
    ser = serial.Serial(args.port, args.baud, timeout=2)
    ser.rts = ser.dtr = True
    log = hartlink.Log()
    log('== probe_window')
    link = hartlink.Link(ser, log)
    assert link.ping(), 'agent not answering'
    u45, u46 = hartlink.roms()
    link.read(0xC082)  # language card: ROM read
    table = {}
    for window in (0, 1):
        for u62 in (0, 1):
            row = {}
            for page in PAGES:
                # set the state before every page: a page read can change it
                link.read(0xCFFF)
                if u62:
                    link.read(0xC300)
                link.read(0xC002 if window else 0xC000)
                data = link.read(page, 8)
                row['%04X' % page] = [name(page, data, u45, u46), hartlink.hexs(data)]
            key = 'window %s, U62 %s' % ('on' if window else 'off', 'on' if u62 else 'off')
            table[key] = row
            log(key)
            for p, (n, h) in row.items():
                log('  %s  %-10s %s' % (p, n, h))
    link.read(0xC000)  # window closed
    link.read(0xCFFF)
    out = os.path.join(hartlink.ROOT, 'data', 'hartlink_window_probe.json')
    json.dump(table, open(out, 'w'), indent=1)
    log('wrote', out)


if __name__ == '__main__':
    main()
