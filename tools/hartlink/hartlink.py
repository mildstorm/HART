# -*- coding: utf-8 -*-
"""HARTLINK: run HART tests from a PC through a Super Serial Card.

The Apple side is agent.a65 (389 bytes at $0800). It is typed in through the
card's own firmware, so no disk is needed:

  1. On the HART, at the Applesoft prompt ], type  IN#2  and Return
     (2 = the card's slot). From then on the card's input is the keyboard.
  2. On the PC:  python tools/hartlink/hartlink.py --port COM5 boot
     The PC types CALL-151, the agent in hex, and 800G. The agent answers
     "HARTLINK1" and the PC reads it back to check every byte.
  3. Tests:      python tools/hartlink/hartlink.py --port COM5 test e11
                 (e11, u62, lc, roms, all) or read / write / call / dump.

Every command and answer is appended to logs/hartlink-<date>.log.

The agent never touches the screen, the keyboard, $C000-$C00F, the card's ROM
or $CFFF, and keeps to $0800-$0BFF, so the ROM-window tests see only the
accesses they ask for (HART docs/13 3.8, docs/14 E11).
"""
import argparse
import datetime
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
AGENT_BIN = os.path.join(HERE, 'agent.bin')
AGENT_SRC = os.path.join(HERE, 'agent.a65')
LOAD = 0x0800
SLOT16_OFFSET = 3
HELLO = b'HARTLINK1'

U45 = os.path.join(ROOT, 'rom', 'U45_CD8.bin')   # $C000-$CFFF image + $D000 Applesoft
U46 = os.path.join(ROOT, 'rom', 'U46_EF5.bin')   # $E000-$FFFF


class LinkError(Exception):
    pass


# ---------------------------------------------------------------- logging

class Log:
    def __init__(self, path=None):
        if path is None:
            os.makedirs(os.path.join(ROOT, 'logs'), exist_ok=True)
            path = os.path.join(ROOT, 'logs', 'hartlink-%s.log' % datetime.date.today().isoformat())
        self.f = open(path, 'a', encoding='utf-8') if path else None
        self.path = path

    def __call__(self, *parts):
        line = ' '.join(str(p) for p in parts)
        print(line)
        if self.f:
            self.f.write('%s %s\n' % (datetime.datetime.now().strftime('%H:%M:%S'), line))
            self.f.flush()


def hexs(data):
    return ' '.join('%02X' % b for b in data)


# ---------------------------------------------------------------- agent image

def agent_image(slot):
    data = bytearray(open(AGENT_BIN, 'rb').read())
    if os.path.getmtime(AGENT_SRC) > os.path.getmtime(AGENT_BIN):
        raise LinkError('agent.bin is older than agent.a65: run  xa -o agent.bin agent.a65  in tools/hartlink')
    data[SLOT16_OFFSET] = slot * 16
    return bytes(data)


def agent_labels():
    labels = {}
    for line in open(os.path.join(HERE, 'agent.lbl'), encoding='ascii'):
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 2 and parts[1].startswith('0x'):
            labels[parts[0]] = int(parts[1], 16)
    return labels


def agent_changing_offsets():
    """Bytes the agent itself rewrites while it runs: its variables and the
    operands of the self-modified LDA/STA/JMP."""
    lab = agent_labels()
    out = set()
    for name in ('count', 'sum', 'ra', 'rx', 'ry'):
        out.add(lab[name] - LOAD)
    for name in ('rdop', 'wrop', 'bop', 'jop'):
        out |= {lab[name] + 1 - LOAD, lab[name] + 2 - LOAD}
    return out


def bootstrap_lines(image, per_line=10):
    """What the PC types into the Apple monitor. Lines stay under 40 columns
    so the screen never scrolls in the middle of one (a scroll takes long
    enough to lose a character at 9600 baud)."""
    lines = ['CALL-151']
    for i in range(0, len(image), per_line):
        chunk = image[i:i + per_line]
        lines.append('%X:%s' % (LOAD + i, ' '.join('%02X' % b for b in chunk)))
    lines.append('%XG' % LOAD)
    return lines


# ---------------------------------------------------------------- link

class Link:
    """The agent protocol over any object with read(n) / write(bytes)."""

    def __init__(self, port, log):
        self.port = port
        self.log = log

    def _read(self, n):
        data = self.port.read(n)
        if len(data) != n:
            raise LinkError('timeout: wanted %d bytes, got %d (%s)' % (n, len(data), hexs(data)))
        return data

    def ping(self):
        self.port.write(b'P')
        return self._read(1) == b'K'

    def version(self):
        self.port.write(b'V')
        return self._read(len(HELLO) + 2)

    def read(self, addr, n=1):
        out = bytearray()
        while n > 0:
            k = min(n, 256)
            self.port.write(bytes([ord('R'), addr & 0xFF, addr >> 8, k & 0xFF]))
            data = self._read(k + 1)
            if sum(data[:k]) & 0xFF != data[k]:
                raise LinkError('checksum at $%04X' % addr)
            out += data[:k]
            addr += k
            n -= k
        return bytes(out)

    def write(self, addr, value):
        self.port.write(bytes([ord('W'), addr & 0xFF, addr >> 8, value & 0xFF]))
        if self._read(1) != b'K':
            raise LinkError('write $%04X not acknowledged' % addr)

    def block(self, addr, data):
        for i in range(0, len(data), 256):
            chunk = data[i:i + 256]
            self.port.write(bytes([ord('B'), (addr + i) & 0xFF, (addr + i) >> 8, len(chunk) & 0xFF]) + chunk)
            if self._read(1)[0] != sum(chunk) & 0xFF:
                raise LinkError('block checksum at $%04X' % (addr + i))

    def call(self, addr, a=0, x=0, y=0):
        self.port.write(bytes([ord('J'), addr & 0xFF, addr >> 8, a, x, y]))
        r = self._read(5)
        if r[0:1] != b'K':
            raise LinkError('call $%04X: bad answer %s' % (addr, hexs(r)))
        return dict(a=r[1], x=r[2], y=r[3], p=r[4])

    # logged helpers for the tests
    def r(self, addr, n=1, note=''):
        data = self.read(addr, n)
        self.log('  R %04X.%04X  %s%s' % (addr, addr + n - 1, hexs(data[:16]) + (' ...' if n > 16 else ''),
                                       ('   ; ' + note) if note else ''))
        return data

    def w(self, addr, value, note=''):
        self.write(addr, value)
        self.log('  W %04X:%02X%s' % (addr, value, ('   ; ' + note) if note else ''))


# ---------------------------------------------------------------- boot

def boot(ser, slot, log, char_delay, line_delay):
    image = agent_image(slot)
    lines = bootstrap_lines(image)
    log('boot: typing %d lines (%d bytes) into the monitor through slot %d' % (len(lines), len(image), slot))
    ser.reset_input_buffer()
    ser.write(b'\r')
    time.sleep(line_delay)
    for n, line in enumerate(lines):
        for ch in line.encode('ascii') + b'\r':
            ser.write(bytes([ch]))
            time.sleep(char_delay)
        time.sleep(line_delay if n < len(lines) - 1 else 0)
        if n % 10 == 0:
            print('  %d/%d %s' % (n + 1, len(lines), line))
    # The card may echo what was typed; look for the agent's hello after 800G.
    deadline = time.time() + 5
    seen = b''
    while time.time() < deadline and HELLO not in seen:
        seen += ser.read(64)
    if HELLO not in seen:
        raise LinkError('no HARTLINK1 from the Apple (got %r). Check IN#%d, baud, cable.' % (seen[-60:], slot))
    time.sleep(0.2)
    ser.reset_input_buffer()
    link = Link(ser, log)
    if not link.ping():
        raise LinkError('agent did not answer P')
    back = link.read(LOAD, len(image))
    changing = agent_changing_offsets()
    bad = [i for i in range(len(image)) if back[i] != image[i] and i not in changing]
    if bad:
        raise LinkError('agent image differs at %s' % ', '.join('$%04X' % (LOAD + i) for i in bad[:8]))
    log('boot: agent running, %d bytes checked' % len(image))
    return link


# ---------------------------------------------------------------- tests

def roms():
    u45 = open(U45, 'rb').read()
    u46 = open(U46, 'rb').read()
    return u45, u46


def verdict(log, name, got, want):
    ok = got == want
    log('  %s %s' % ('OK  ' if ok else 'DIFF', name))
    if not ok:
        log('       want %s' % hexs(want[:16]))
    return ok


def test_e11(link, log):
    """The monitor reads of 2026-12-09, now without screen output between them."""
    u45, u46 = roms()
    log('test e11: ROM window, U51 dump vs real board (docs/14 E11)')
    link.r(0xCFFF, 1, 'expansion ROM off')
    link.r(0xC800, 8, 'off: floating bus expected')
    c3 = link.r(0xC300, 8, 'slot 3 page, turns U62 on')
    c8 = link.r(0xC800, 8, 'U62 on')
    c6 = link.r(0xC600, 8)
    c7 = link.r(0xC700, 8)
    c1 = link.r(0xC100, 8)
    d0 = link.r(0xD000, 8)
    e0 = link.r(0xE000, 8)
    std = dict(c3=u45[0x300:0x308], c8=u45[0x800:0x808], c6=u45[0x600:0x608], c7=u45[0x700:0x708],
               d0=u45[0x1000:0x1008], e0=u46[0:8])
    dump = dict(c1=u45[0x100:0x108], d0=u45[0:8])
    log('  standard Apple + Videx-style slot 3 (what the emulator does):')
    s = all([verdict(log, 'C300', c3, std['c3']), verdict(log, 'C800 (on)', c8, std['c8']),
             verdict(log, 'C600', c6, std['c6']), verdict(log, 'C700', c7, std['c7']),
             verdict(log, 'D000 Applesoft', d0, std['d0']), verdict(log, 'E000', e0, std['e0'])])
    log('  U51 dump prediction with U62 on: C100 = U45 front, D000 = U45 front, C6 page empty:')
    d = [c1 == dump['c1'], d0 == dump['d0'], c6 != std['c6']]
    log('    C100 %s, D000 %s, C600 empty %s' % tuple('yes' if v else 'no' for v in d))
    log('  -> %s' % ('standard behaviour; the dump fits it when U51 pin 15 = U62 AND $C800-$CFFF '
                     '(tools/hartlink/probe_window.py, docs/13 3.8)' if s and not any(d)
                     else 'mixed result, look at the lines above'))


def test_u62(link, log):
    """What turns the 80-column expansion ROM (U62) off: only $CFFF as on an
    Apple II, or any access with A10.A9 = 11 as measured (docs/13 3.8)?"""
    u45, _ = roms()
    on = u45[0x800:0x808]
    log('test u62: what switches the expansion ROM off')

    def is_on(note):
        got = link.r(0xC800, 8, note)
        state = 'ON' if got == on else 'off'
        log('    -> %s' % state)
        return state

    link.r(0xCFFF, 1)
    is_on('after $CFFF')
    link.r(0xC300, 1)
    is_on('after $C300')
    link.r(0x0600, 1, 'RAM read, A10.A9 = 11')
    is_on('after reading $0600')
    link.r(0xC300, 1)
    link.w(0x067B, 0x00, 'RAM write (screen hole), as the firmware STA $067B')
    is_on('after writing $067B')
    link.r(0xC300, 1)
    link.r(0x0E00, 1, 'RAM read, A10.A9 = 11')
    is_on('after reading $0E00')
    link.r(0xC300, 1)
    link.r(0xCE00, 1, '$CE00, A10.A9 = 11 inside $C800')
    is_on('after reading $CE00')
    link.r(0xC300, 1)
    link.r(0xCC00, 1, '$CC00, A10.A9 = 10')
    is_on('after reading $CC00')
    link.r(0xC300, 1)
    link.r(0xCFFE, 1)
    is_on('after reading $CFFE')
    link.r(0xCFFF, 1)
    is_on('after reading $CFFF')


def test_lc(link, log):
    """Language card (U49 + U50 GAL): bank switching and write protect."""
    log('test lc: language card')
    rom_d0 = roms()[0][0x1000:0x1002]
    ok = True

    def check(note, addr, want):
        nonlocal ok
        got = link.r(addr, len(want), note)
        good = got == bytes(want)
        ok &= good
        log('    %s want %s' % ('OK  ' if good else 'DIFF', hexs(want)))

    link.r(0xC082, 1, 'ROM read, write protect')
    check('ROM', 0xD000, rom_d0)
    link.r(0xC083, 1); link.r(0xC083, 1, 'RAM bank 2 read + write')
    link.w(0xD000, 0xAA); link.w(0xD001, 0x55)
    check('bank 2 RAM', 0xD000, [0xAA, 0x55])
    link.r(0xC08B, 1); link.r(0xC08B, 1, 'RAM bank 1 read + write')
    link.w(0xD000, 0x11); link.w(0xD001, 0x22)
    check('bank 1 RAM', 0xD000, [0x11, 0x22])
    link.r(0xC083, 1); link.r(0xC083, 1, 'back to bank 2')
    check('bank 2 kept', 0xD000, [0xAA, 0x55])
    link.w(0xE000, 0x5A); link.w(0xFFF0, 0xA5)
    check('$E000 RAM', 0xE000, [0x5A])
    check('$FFF0 RAM', 0xFFF0, [0xA5])
    link.r(0xC080, 1, 'RAM bank 2 read, write protect')
    link.w(0xD000, 0x00, 'must not stick')
    check('write protected', 0xD000, [0xAA, 0x55])
    link.r(0xC081, 1); link.r(0xC081, 1, 'ROM read, RAM bank 2 write')
    link.w(0xD000, 0x77)
    check('ROM visible', 0xD000, rom_d0)
    link.r(0xC083, 1); link.r(0xC083, 1)
    check('write went to RAM', 0xD000, [0x77, 0x55])
    link.r(0xC083, 1)
    link.r(0xC082, 1, 'one read, then $C082: no write enable')
    link.r(0xC083, 1, 'single read of $C083 after an even address')
    link.w(0xD001, 0x99, 'must not stick (only one read)')
    check('single read does not enable write', 0xD000, [0x77, 0x55])
    link.r(0xC082, 1, 'back to ROM')
    check('ROM again', 0xD000, rom_d0)
    log('  -> %s' % ('language card OK' if ok else 'language card DIFFERS, see above'))


def test_roms(link, log):
    """Every ROM byte the main CPU can see, against the dumps."""
    u45, u46 = roms()
    log('test roms: whole ROMs against rom/U45_CD8.bin and rom/U46_EF5.bin')
    link.r(0xC082, 1, 'language card: ROM')
    link.r(0xCFFF, 1)

    def cmp(name, addr, want):
        got = link.read(addr, len(want))
        bad = [i for i in range(len(want)) if got[i] != want[i]]
        log('  %s %s $%04X-$%04X%s' % ('OK  ' if not bad else 'DIFF', name, addr, addr + len(want) - 1,
                                     '' if not bad else ' (%d bytes, first at $%04X: %02X want %02X)'
                                     % (len(bad), addr + bad[0], got[bad[0]], want[bad[0]])))
        return not bad

    for slot in (3, 6, 7):
        link.r(0xCFFF, 1)
        cmp('slot %d page' % slot, 0xC000 + slot * 0x100, u45[slot * 0x100:(slot + 1) * 0x100])
    link.r(0xCFFF, 1)
    link.r(0xC300, 1)
    cmp('80-column expansion ROM', 0xC800, u45[0x800:0xE00])
    link.r(0xCFFF, 1)
    cmp('Applesoft $D000', 0xD000, u45[0x1000:0x2000])
    cmp('Applesoft $E000 + monitor', 0xE000, u46)


RAM_AREAS = [(0x0200, 0x03F0), (0x0400, 0x0800), (0x0C00, 0xC000)]   # not $00-$1FF, the agent, $3F0-$3FF


def ram_pattern(addr, n, seed):
    """A byte that differs on every address line: low ^ high ^ seed."""
    return bytes(((a & 0xFF) ^ (a >> 8) ^ seed) & 0xFF for a in range(addr, addr + n))


def test_ram(link, log):
    """Main RAM: write an address pattern and its inverse to every byte the
    agent does not use ($0200-$03EF, $0400-$07FF screen, $0C00-$BFFF), read
    back, and report bad bits by 16KB bank (U-number by bank is in docs)."""
    log('== RAM: write / read $0200-$BFFF (not $0000-$01FF, $03F0-$03FF, agent $0800-$0BFF)')
    bad = {}
    for seed in (0x55, 0xAA):
        for start, end in RAM_AREAS:
            for a in range(start, end, 256):
                n = min(256, end - a)
                link.block(a, ram_pattern(a, n, seed))
        for start, end in RAM_AREAS:
            for a in range(start, end, 256):
                n = min(256, end - a)
                want = ram_pattern(a, n, seed)
                got = link.read(a, n)
                for i in range(n):
                    if got[i] != want[i]:
                        bank = (a + i) >> 14
                        bad.setdefault(bank, [0, 0])
                        bad[bank][0] |= got[i] ^ want[i]
                        bad[bank][1] += 1
                        if bad[bank][1] <= 4:
                            log('  BAD $%04X want %02X got %02X' % (a + i, want[i], got[i]))
        log('  pass seed %02X done' % seed)
    if not bad:
        log('  -> RAM OK (%d bytes x 2 patterns)' % sum(e - s for s, e in RAM_AREAS))
        return True
    for bank, (bits, n) in sorted(bad.items()):
        log('  -> RAM BAD $%04X-$%04X: %d bytes, bad data bits %s' % (
            bank << 14, (bank << 14) + 0x3FFF, n, ' '.join('D%d' % b for b in range(8) if bits >> b & 1)))
    return False


def test_u68(link, log):
    """U68 (2KB, U64's RAM and the 80-column screen) through the HART
    window: $C002 opens it at $E000-$EFFF. Page by page ($E000-$E6FF; $E7xx
    holds U64's live variables and is only read): save, write an address
    pattern and its inverse, read back, put the saved bytes back. Then check
    that $E800-$EFFF mirrors $E000-$E7FF. The window is closed with $C000."""
    log('== U68: window on, write / read $E000-$E6FF page by page, restore; $E800 mirror')
    bad = 0
    bits = 0
    link.read(0xC002, 1)
    try:
        for a in range(0xE000, 0xE700, 0x100):
            saved = link.read(a, 256)
            for seed in (0x55, 0xAA):
                want = ram_pattern(a, 256, seed)
                link.block(a, want)
                got = link.read(a, 256)
                for i in range(256):
                    if got[i] != want[i]:
                        bad += 1
                        bits |= got[i] ^ want[i]
                        if bad <= 8:
                            log('  BAD $%04X want %02X got %02X' % (a + i, want[i], got[i]))
            link.block(a, saved)
            if link.read(a, 256) != saved:
                log('  restore of $%04X page did not read back' % a)
        lo = link.read(0xE000, 256)
        hi = link.read(0xE800, 256)
        mirror = lo == hi
        log('  $E800 page %s $E000 page' % ('==' if mirror else '!='))
    finally:
        link.read(0xC000, 1)
    if bad == 0 and mirror:
        log('  -> U68 OK (1792 bytes x 2 patterns, mirror at $E800)')
        return True
    log('  -> U68 BAD: %d bytes, bad data bits %s, mirror %s' % (
        bad, ' '.join('D%d' % b for b in range(8) if bits >> b & 1) or '-', 'OK' if mirror else 'NO'))
    return False


TESTS = dict(e11=test_e11, u62=test_u62, lc=test_lc, roms=test_roms, ram=test_ram, u68=test_u68)


# ---------------------------------------------------------------- keys

KEY_NAMES = {0x88: 'Ctrl-H / <-', 0x95: 'Ctrl-U / ->', 0x8A: 'Ctrl-J / down?', 0x8B: 'Ctrl-K / up?',
             0x8D: 'Return', 0x9B: 'Esc', 0xA0: 'Space', 0xFF: 'Del?'}


def key_name(code):
    if code in KEY_NAMES:
        return KEY_NAMES[code]
    c = code & 0x7F
    if c < 0x20:
        return 'Ctrl-%s' % chr(c + 0x40)
    return "'%s'" % chr(c)


def watch_keys_u68(link, log, seconds=None):
    """Like watch_keys, but also opens the HART window ($C002, A1 = 1) each
    round to read U64's key copies in U68 ($E7DD = code as sent, $E7EF) and
    reports every change, then closes it again with the $C000 read that also
    checks the Apple key strobe. In Hangul mode U64 sends codes without bit 7,
    so $C000 alone never shows them (HART docs/14 E3)."""
    log('keys --u68: press keys on the HART keyboard (Ctrl+C on the PC to stop)')
    last = None
    n = 0
    end = time.time() + seconds if seconds else None
    try:
        while end is None or time.time() < end:
            link.read(0xC002, 1)                  # window on
            dd = link.read(0xE7DD, 1)[0]
            ef = link.read(0xE7EF, 1)[0]
            v = link.read(0xC000, 1)[0]           # window off + Apple key
            if (dd, ef) != last:
                if last is not None:
                    log('  U68  $E7DD %02X  $E7EF %02X  (%s)' % (dd, ef, key_name(dd | 0x80)))
                last = (dd, ef)
            if v & 0x80:
                link.read(0xC010, 1)
                n += 1
                log('  key %3d  $%02X  %s' % (n, v, key_name(v)))
    except KeyboardInterrupt:
        pass
    log('keys --u68: %d Apple key strobes' % n)


def watch_keys(link, log, seconds=None):
    """Poll the keyboard the way the monitor does: LDA $C000 until bit 7 is
    set, then touch $C010 to clear the strobe. Reading $C000 also turns the
    HART window latch off (A1 = 0), which is the normal Applesoft state.
    Stops after `seconds` or on Ctrl+C; prints a summary of distinct codes."""
    log('keys: press keys on the HART keyboard (Ctrl+C on the PC to stop)')
    seen = {}
    n = 0
    end = time.time() + seconds if seconds else None
    try:
        while end is None or time.time() < end:
            v = link.read(0xC000, 1)[0]
            if v & 0x80:
                link.read(0xC010, 1)
                n += 1
                seen[v] = seen.get(v, 0) + 1
                log('  key %3d  $%02X  %s' % (n, v, key_name(v)))
    except KeyboardInterrupt:
        pass
    log('keys: %d presses, %d distinct codes' % (n, len(seen)))
    for v in sorted(seen):
        log('  $%02X  %-16s x%d' % (v, key_name(v), seen[v]))
    return seen


# ---------------------------------------------------------------- main

def open_port(args):
    import serial
    ser = serial.Serial(args.port, args.baud, timeout=args.timeout, rtscts=False)
    ser.rts = True   # the card's CTS: the 6551 only sends while it is asserted
    ser.dtr = True
    return ser


def num(s):
    return int(s.replace('$', ''), 16)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', required=True, help='PC serial port, e.g. COM5')
    ap.add_argument('--baud', type=int, default=9600, help='the card\'s DIP switch rate (default 9600)')
    ap.add_argument('--slot', type=int, default=2, help='the card\'s slot (default 2)')
    ap.add_argument('--timeout', type=float, default=2.0)
    ap.add_argument('--char-delay', type=float, default=0.004, help='boot: seconds between typed characters')
    ap.add_argument('--line-delay', type=float, default=0.3, help='boot: seconds after each Return')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('boot', help='type the agent in through IN#slot and start it')
    sub.add_parser('lines', help='only print what boot would type')
    sub.add_parser('ping')
    p = sub.add_parser('read'); p.add_argument('addr'); p.add_argument('n', nargs='?', default='1')
    p = sub.add_parser('write'); p.add_argument('addr'); p.add_argument('values', nargs='+')
    p = sub.add_parser('call'); p.add_argument('addr'); p.add_argument('a', nargs='?', default='0')
    p.add_argument('x', nargs='?', default='0'); p.add_argument('y', nargs='?', default='0')
    p = sub.add_parser('dump'); p.add_argument('addr'); p.add_argument('n'); p.add_argument('file')
    p = sub.add_parser('test'); p.add_argument('names', nargs='+', choices=list(TESTS) + ['all'])
    p = sub.add_parser('keys', help='show the code of every key pressed on the HART keyboard')
    p.add_argument('--seconds', type=float, default=None, help='stop after this long (default: Ctrl+C)')
    p.add_argument('--u68', action='store_true', help='also watch U64\'s key copy in U68 (Hangul mode keys)')
    args = ap.parse_args(argv)

    if args.cmd == 'lines':
        for line in bootstrap_lines(agent_image(args.slot)):
            print(line)
        return 0

    log = Log()
    log('== hartlink %s (port %s, %d baud, slot %d)' % (' '.join(sys.argv[1:]), args.port, args.baud, args.slot))
    ser = open_port(args)
    try:
        if args.cmd == 'boot':
            boot(ser, args.slot, log, args.char_delay, args.line_delay)
            return 0
        ser.reset_input_buffer()
        link = Link(ser, log)
        if not link.ping():
            raise LinkError('no answer: is the agent running? (hartlink.py boot)')
        if args.cmd == 'ping':
            log('agent answers')
        elif args.cmd == 'read':
            addr, n = num(args.addr), num(args.n)
            data = link.read(addr, n)
            for i in range(0, n, 16):
                log('%04X- %s' % (addr + i, hexs(data[i:i + 16])))
        elif args.cmd == 'write':
            addr = num(args.addr)
            for i, v in enumerate(args.values):
                link.w(addr + i, num(v))
        elif args.cmd == 'call':
            r = link.call(num(args.addr), num(args.a), num(args.x), num(args.y))
            log('call %s -> A=%02X X=%02X Y=%02X P=%02X' % (args.addr, r['a'], r['x'], r['y'], r['p']))
        elif args.cmd == 'dump':
            data = link.read(num(args.addr), num(args.n))
            open(args.file, 'wb').write(data)
            log('dump %s %s -> %s' % (args.addr, args.n, args.file))
        elif args.cmd == 'keys':
            (watch_keys_u68 if args.u68 else watch_keys)(link, log, args.seconds)
        elif args.cmd == 'test':
            names = list(TESTS) if 'all' in args.names else args.names
            for name in names:
                TESTS[name](link, log)
        return 0
    except LinkError as e:
        log('ERROR', e)
        return 1
    finally:
        ser.close()


if __name__ == '__main__':
    sys.exit(main())
