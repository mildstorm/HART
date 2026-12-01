# -*- coding: utf-8 -*-
"""GAL16V8 (simple mode) JEDEC를 퓨즈 맵에서 다시 논리로 풀어 PROM 덤프와 256칸 비교.

    python tools/gal16v8_check.py gal/U50.jed rom/U50_1.bin

galasm과 별개로 퓨즈를 직접 해석한다 (GAL16V8 데이터시트 배치):
  * 퓨즈 0–2047: AND 배열 64행 × 32열. 행 = OLMC×8 + 항, OLMC 0 = 핀 19 … OLMC 7 = 핀 12.
    열 쌍(2k, 2k+1) = 입력 하나의 참/반전. 입력 핀 2–9 = 열 0, 4, 8, … 28.
    JEDEC 0 = 퓨즈가 남아 있음 = 그 항목이 AND에 들어감.
  * 2048–2055: OLMC별 XOR(출력 극성), 2056–2119: 서명, 2120–2127: AC1,
    2128–2191: 항 사용(PTD, 1 = 사용), 2192: SYN, 2193: AC0.
82S129 주소 비트 A0..A7 = 칩 핀 5 6 7 4 3 2 1 15 → 어댑터로 GAL 핀 2..9 (docs/18 3.1).
출력 O1..O4 = 82S129 핀 12 11 10 9 = GAL 핀 12 13 14 15, 덤프 비트 0..3.
"""
import sys


def load_jed(path):
    text = open(path, encoding='ascii', errors='replace').read()
    fields = text.split('*')
    n = 2194
    default = 0
    fuses = None
    for f in fields:
        f = f.strip()
        if f.startswith('QF'):
            n = int(f[2:])
        elif f.startswith('F') and f[1:].strip() in ('0', '1'):
            default = int(f[1:].strip())
    fuses = [default] * n
    for f in fields:
        f = f.strip()
        if f.startswith('L'):
            parts = f[1:].split(None, 1)
            addr = int(parts[0])
            bits = ''.join(ch for ch in (parts[1] if len(parts) > 1 else '') if ch in '01')
            for i, b in enumerate(bits):
                fuses[addr + i] = int(b)
    return fuses


def main():
    jed, rom = sys.argv[1], sys.argv[2]
    fz = load_jed(jed)
    dump = open(rom, 'rb').read()
    syn, ac0 = fz[2192], fz[2193]
    print('SYN=%d AC0=%d (simple mode = SYN 1, AC0 0)' % (syn, ac0))
    col_of_gal_pin = {2: 0, 3: 4, 4: 8, 5: 12, 6: 16, 7: 20, 8: 24, 9: 28}
    olmc_of_pin = {19 - i: i for i in range(8)}
    out_pins = [12, 13, 14, 15]  # O1..O4
    for pin in out_pins:
        print('pin %d: XOR=%d AC1=%d terms used=%d' % (
            pin, fz[2048 + olmc_of_pin[pin]], fz[2120 + olmc_of_pin[pin]],
            sum(fz[2128 + olmc_of_pin[pin] * 8 + t] for t in range(8))))
    best = None
    for true_odd in (False, True):          # which column of a pair is the true input
        for xor_active_high in (True, False):
            bad = 0
            for a in range(256):
                gal_in = {2 + i: (a >> i) & 1 for i in range(8)}   # GAL pin 2+i = A_i
                for k, pin in enumerate(out_pins):
                    o = olmc_of_pin[pin]
                    acc = 0
                    for t in range(8):
                        row = o * 8 + t
                        if not fz[2128 + row]:
                            continue
                        # a row with both halves of any column pair intact is always 0
                        # (galasm leaves unused rows fully intact)
                        if any(fz[row * 32 + 2 * p] == 0 and fz[row * 32 + 2 * p + 1] == 0
                               for p in range(16)):
                            continue
                        term = 1
                        any_conn = False
                        for pin_in, col in col_of_gal_pin.items():
                            v = gal_in[pin_in]
                            tcol, ccol = (col + 1, col) if true_odd else (col, col + 1)
                            if fz[row * 32 + tcol] == 0:
                                any_conn = True
                                term &= v
                            if fz[row * 32 + ccol] == 0:
                                any_conn = True
                                term &= 1 - v
                        # columns for other pins (1, 11, feedback) must be disconnected
                        others = [c for c in range(32) if c // 4 * 4 not in col_of_gal_pin.values()
                                  or (c % 4) >= 2]
                        for c in others:
                            if fz[row * 32 + c] == 0:
                                term = None
                        if term is None:
                            bad += 1000
                            break
                        acc |= term
                    xb = fz[2048 + o]
                    out = acc if (xb == 1) == xor_active_high else 1 - acc
                    if out != (dump[a] >> k) & 1:
                        bad += 1
            if best is None or bad < best[0]:
                best = (bad, true_odd, xor_active_high)
    bad, true_odd, xah = best
    print('best reading: true column %s, XOR=1 means %s -> mismatches %d / 1024' % (
        'odd' if true_odd else 'even', 'active-high' if xah else 'active-low', bad))
    print('RESULT:', 'all 256 entries x 4 outputs match the dump' if bad == 0 else 'MISMATCH')
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
