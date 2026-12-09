# -*- coding: utf-8 -*-
"""메인 롬 선택 사슬(U51 → U36 → U35 → U45/U46 /CE)을 두 PROM 덤프로 계산 (docs/13 3.8, E11).

    python tools/rom_window_sim.py [--invert-p15]

측정된 배선:
  U51 입력: 1 = U64 R/W, 2 = NOR(창 래치 /Q, $Cxxx), 3 = NAND(U22 Y3, Y6, Y7) = $C3/$C6/$C7 페이지면 1,
            4 = U77 1Y2(U64가 U68 접근 중이면 0), 5 = U83 4Q(U64 래치 비트 3), 6 = U35 2Y2,
            7 = Φ0, 15 = U48 2Y = NOR(U62 /2Q, U62 /2Q) = U62 2Q(확장 롬 켜짐)
  U36 입력: 1 = U51 O4, 2 = NAND(A15,A14), 3 = U49 4Q, 4 = 버퍼 R/W, 5 = U49 2Q, 6 = A13, 7 = 버퍼 A12, 15 = U49 3Q
  U35 2번: /2G = NAND(Φ0, U36 O4), 2A = U36 O2, 2B = U36 O1 → 2Y0 = U45 /CE, 2Y1 = U46 /CE, 2Y2 = U51 핀 6, 2Y3 = 연결 없음
  롬 A12 = U36 O3
82S129 주소 비트 A0..A7 = 칩 핀 5 6 7 4 3 2 1 15, 출력 O1..O4 = 핀 12 11 10 9 = 덤프 비트 0..3.
--invert-p15: U51 핀 15를 U62 /2Q로 보고 계산(U62 출력 핀 해석이 한 핀 어긋났을 경우).
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
U51 = open(os.path.join(ROOT, 'rom/U51_2.bin'), 'rb').read()
U36 = open(os.path.join(ROOT, 'rom/U36_3.bin'), 'rb').read()
ORDER = [5, 6, 7, 4, 3, 2, 1, 15]
# 2026-12-09 HARTLINK: the dumps match all 60 board reads only if U51 pin 15
# is U62 on AND $C800-$CFFF (one input of U48's NOR is a $C800 select, not a
# second U62 /2Q). --as-recorded computes with the old record instead.
C800_GATED = '--as-recorded' not in sys.argv


def prom(d, pins):
    v = d[sum(pins[p] << i for i, p in enumerate(ORDER))]
    return {12: v & 1, 11: (v >> 1) & 1, 10: (v >> 2) & 1, 9: (v >> 3) & 1}


def select(addr, u62_on, window=1, p5=0, lc=(0, 0, 0), rw=1, invert_p15=False):
    """메인 CPU가 Φ0 High에서 addr을 읽을 때 고르는 칩. lc = (U49 4Q, 2Q, 3Q)."""
    a15, a14, a13, a12 = (addr >> 15) & 1, (addr >> 14) & 1, (addr >> 13) & 1, (addr >> 12) & 1
    cxxx = 1 if addr >> 12 == 0xC else 0
    p3 = 1 if (addr >> 8) in (0xC3, 0xC6, 0xC7) else 0
    p2 = 1 if (window and not cxxx) else 0
    p15 = (1 - u62_on) if invert_p15 else u62_on
    if C800_GATED and not 0xC800 <= addr < 0xD000:
        p15 = 0  # pin 15 = U62 on AND $C800-$CFFF (fits the board, docs/13 3.8)
    y2 = 1
    for _ in range(3):  # U35 2Y2 feeds back into U51 pin 6
        o51 = prom(U51, {1: 1, 2: p2, 3: p3, 4: 1, 5: p5, 6: y2, 7: 1, 15: p15})
        o36 = prom(U36, {1: o51[9], 2: 1 - (a15 & a14), 3: lc[0], 4: rw, 5: lc[1], 6: a13, 7: a12, 15: lc[2]})
        en, idx = o36[9], (o36[12] << 1) | o36[11]
        y2 = 0 if (en and idx == 2) else 1
    if not en:
        return 'RAM/no ROM'
    return {0: 'U45', 1: 'U46', 2: 'U68 window', 3: 'none (2Y3)'}[idx] + (' A12=%d' % o36[10] if idx < 2 else '')


def main():
    inv = '--invert-p15' in sys.argv
    print('U51 pin 15 = %s%s' % ('U62 /2Q (inverted test)' if inv else 'U62 2Q',
                                 ' AND $C800-$CFFF (fits the board)' if C800_GATED else ' (old record)'))
    for window in (1, 0):
        print('window latch %s' % ('on' if window else 'off'))
        for a in (0xC100, 0xC300, 0xC600, 0xC700, 0xC800, 0xC885, 0xCFFF, 0xD000, 0xE000, 0xF000):
            print('  $%04X  U62 off: %-18s U62 on: %s' % (
                a, select(a, 0, window, invert_p15=inv), select(a, 1, window, invert_p15=inv)))


if __name__ == '__main__':
    main()
