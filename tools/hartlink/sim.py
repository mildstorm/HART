# -*- coding: utf-8 -*-
"""Check HARTLINK without hardware: py65 runs the real Apple monitor
(rom/U46_EF5.bin), the bootstrap lines are typed in through the keyboard
port (on the board the card's IN#n firmware plays that part), 800G starts the
agent, and a fake 6551 in slot 2 carries the protocol.

    python tools/hartlink/sim.py

Checks: the monitor stores every agent byte, the agent says hello, every
command works, and after the start the agent itself never touches the screen,
the keyboard/window latch $C000-$C00F, $C100-$CFFF or any address with
A10.A9 = 11 (only the addresses the PC asks for).
"""
import os
import sys

from py65.devices.mpu6502 import MPU
from py65.memory import ObservableMemory

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hartlink  # noqa: E402

SLOT = 2
ACIA = 0xC088 + SLOT * 16


class Machine:
    def __init__(self):
        self.ram = bytearray(0x10000)
        u45, u46 = hartlink.roms()
        self.ram[0xE000:0x10000] = u46
        self.ram[0xD000:0xE000] = u45[0x1000:0x2000]
        self.keys = []
        self.rx = []        # PC -> Apple
        self.tx = bytearray()
        self.trace = None   # set of (addr, 'r'/'w') once the agent runs
        self.stuck = None   # (from, to, and-mask): a fake bad RAM bit
        mem = ObservableMemory(subject=self.ram)
        mem.subscribe_to_read(range(0x0000, 0x10000), self._read)
        mem.subscribe_to_write(range(0x0000, 0x10000), self._write)
        self.mem = mem
        self.mpu = MPU(memory=mem)

    def _read(self, a):
        if self.trace is not None:
            self.trace.append((a, 'r'))
        if a == 0xC000:
            return (self.keys[0] | 0x80) if self.keys else 0x00
        if a == 0xC010:
            if self.keys:
                self.keys.pop(0)
            return 0
        if a == ACIA + 1:  # status
            return 0x10 | (0x08 if self.rx else 0)
        if a == ACIA:
            return self.rx.pop(0) if self.rx else 0
        return self.ram[a]

    def _write(self, a, v):
        if self.trace is not None:
            self.trace.append((a, 'w'))
        if a == 0xC010 and self.keys:
            self.keys.pop(0)
        if a == ACIA:
            self.tx.append(v)
        if a >= 0xC000:
            return self.ram[a]  # ROM / I/O: keep
        if self.stuck and self.stuck[0] <= a < self.stuck[1]:
            return v & self.stuck[2]
        return v

    def run(self, steps):
        for _ in range(steps):
            self.mpu.step()


class SimPort:
    """hartlink.Link's port, backed by the machine."""

    def __init__(self, m):
        self.m = m

    def write(self, data):
        self.m.rx.extend(data)

    def read(self, n):
        for _ in range(400):
            if len(self.m.tx) >= n:
                break
            self.m.run(2000)
        out = bytes(self.m.tx[:n])
        del self.m.tx[:n]
        return out


def main():
    m = Machine()
    image = hartlink.agent_image(SLOT)
    lines = hartlink.bootstrap_lines(image)
    # Monitor already running (CALL-151 on the board): vectors and entry.
    m.ram[0x36:0x38] = bytes([0xF0, 0xFD])   # CSW = COUT1
    m.ram[0x38:0x3A] = bytes([0x1B, 0xFD])   # KSW = KEYIN
    m.mpu.pc = 0xFF69                        # MONZ
    m.mpu.sp = 0xFF
    for line in lines[1:]:                   # CALL-151 is for Applesoft
        m.keys.extend(line.encode('ascii') + b'\r')
    for _ in range(2000):
        m.run(5000)
        if hartlink.HELLO in m.tx:
            break
    assert m.ram[0x0800:0x0800 + len(image)] == image, 'monitor did not store the agent'
    assert hartlink.HELLO in m.tx, 'no hello: %r' % bytes(m.tx)
    print('boot: %d lines typed, agent stored and running, hello %r' % (len(lines), bytes(m.tx).strip()))
    m.tx.clear()

    log = hartlink.Log(path='')
    link = hartlink.Link(SimPort(m), log)
    m.trace = []
    asked = set()

    def ask(a, n=1):
        asked.update(range(a, a + n))

    assert link.ping()
    assert link.version().startswith(hartlink.HELLO)
    u45, u46 = hartlink.roms()
    ask(0xD000, 0x3000)
    got = link.read(0xD000, 0x3000)
    assert got == u45[0x1000:0x2000] + u46, 'ROM read differs'
    ask(0x2000)
    link.write(0x2000, 0x5A)
    ask(0x2000)
    assert link.read(0x2000, 1) == b'\x5a'
    data = bytes(range(256)) + b'\x99' * 44
    ask(0x3000, len(data))
    link.block(0x3000, data)
    ask(0x3000, len(data))
    assert link.read(0x3000, len(data)) == data
    routine = bytes([0xA9, 0x42, 0xA2, 0x17, 0x38, 0x60])   # LDA #$42 LDX #$17 SEC RTS
    ask(0x0300, len(routine))
    link.block(0x0300, routine)
    asked.update(range(0x0300, 0x0306))
    r = link.call(0x0300, 1, 2, 3)
    assert (r['a'], r['x'], r['y']) == (0x42, 0x17, 3) and r['p'] & 1, r
    ask(0x0600)
    link.read(0x0600, 1)        # a commanded A10.A9 = 11 access is allowed
    # boot check: read back the agent and compare, as hartlink.boot does
    ask(0x0800, len(image))
    back = link.read(0x0800, len(image))
    changing = hartlink.agent_changing_offsets()
    bad = [i for i in range(len(image)) if back[i] != image[i] and i not in changing]
    assert not bad, bad
    print('protocol: P V R W B J all work; 12KB ROM read matches the dumps')

    stray = set()
    for a, kind in m.trace:
        if a in asked:
            continue
        if 0x0800 <= a < 0x0C00 or a < 0x0200 or a in (ACIA, ACIA + 1, ACIA + 2):
            continue
        stray.add((a, kind))
    assert not stray, 'agent touched %s' % sorted('%04X%s' % s for s in stray)[:20]
    bad11 = [a for a, _ in m.trace if a not in asked and (a >> 9) & 3 == 3]
    assert not bad11, 'A10.A9 = 11 access %s' % ['%04X' % a for a in bad11[:10]]
    print('accesses: only $0000-$01FF, $0800-$0BFF, the 6551 and the asked addresses (%d accesses checked)'
          % len(m.trace))
    # RAM test passes on good RAM and finds a stuck bit
    m.trace = None
    assert hartlink.test_ram(link, log)
    m.stuck = (0x4000, 0x8000, 0xF7)
    assert not hartlink.test_ram(link, log)
    m.stuck = None
    print('ram: good RAM passes, a stuck D3 in $4000-$7FFF is found')
    # keys: three presses on the fake keyboard come back in order, strobe cleared
    m.trace = None
    m.keys.extend([0x41, 0x0D, 0x15])
    seen = hartlink.watch_keys(link, log, seconds=3)
    assert seen == {0xC1: 1, 0x8D: 1, 0x95: 1} and not m.keys, (seen, m.keys)
    print('keys: A, Return, -> read from $C000 and cleared through $C010')
    print('all OK')


if __name__ == '__main__':
    main()
