"""Show Apple II graphics test screens on the HART through the HARTLINK agent.
usage: gfx.py lores|hires|mixed|text [COMx]  (agent must be running: hartlink.py boot)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serial
import hartlink


def text_addr(row):
    return 0x0400 + (row & 7) * 0x80 + (row >> 3) * 0x28


def hgr_addr(y):
    return 0x2000 + (y & 7) * 0x400 + ((y >> 3) & 7) * 0x80 + (y >> 6) * 0x28


def main():
    mode = sys.argv[1]
    ser = serial.Serial(sys.argv[2] if len(sys.argv) > 2 else 'COM17', 9600, timeout=5)
    log = lambda s: print(s, flush=True)
    link = hartlink.Link(ser, log)
    assert link.ping(), 'agent not answering'
    if mode in ('lores', 'mixed'):
        # 16 colour bars: column x gets colour x*16//40, top and bottom halves of a cell alike
        for row in range(24):
            data = bytes(((x * 16 // 40) * 0x11) for x in range(40))
            if mode == 'mixed' and row >= 20:
                data = bytes(0xC1 + (x % 26) for x in range(40))   # "ABC..." in the 4 text lines
            link.block(text_addr(row), data)
        for sw in (0xC050, 0xC054, 0xC056, 0xC053 if mode == 'mixed' else 0xC052):
            link.read(sw, 1)
    elif mode == 'hires':
        # 8 vertical bands of 5 bytes: black, white, violet, green, blue, orange, white, black;
        # every 16th line all white so line order shows
        bands = [(0x00, 0x00), (0x7F, 0x7F), (0x55, 0x2A), (0x2A, 0x55),
                 (0xD5, 0xAA), (0xAA, 0xD5), (0xFF, 0xFF), (0x00, 0x00)]
        for y in range(192):
            if y % 16 == 0:
                data = bytes([0x7F] * 40)
            else:
                data = bytes(bands[x // 5][x & 1] for x in range(40))
            link.block(hgr_addr(y), data)
        for sw in (0xC050, 0xC052, 0xC054, 0xC057):
            link.read(sw, 1)
    elif mode == 'text':
        for sw in (0xC051, 0xC054, 0xC056):
            link.read(sw, 1)
        for row in range(24):
            link.block(text_addr(row), bytes([0xA0] * 40))
    print('done', mode)


main()
