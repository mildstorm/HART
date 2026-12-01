# -*- coding: utf-8 -*-
"""U50(GAL) + U49(74LS175)를 언어 카드(Language Card) 동작 명세와 비교하는 시뮬레이션.

    python tools/u50_lc_sim.py gal/U50.jed

U49는 `$C080–$C08F` 접근이 끝날 때(U23 Y0) U50 O1–O3과 메인 A3을 받는다 (docs/13 3.2.1):
  1Q = 쓰기 준비(PRE-WRITE), 2Q = 쓰기 허용(WRITE ENABLE), 3Q = RAM 읽기, 4Q = 뱅크(A3).
U50 입력(어댑터 GAL 핀 2–9): A13, A12, U49 2Q, A0, R/W, A1, NAND(A15,A14), U49 1Q.
GAL 출력은 gal/U50.jed 퓨즈 맵을 직접 풀어 계산(gal16v8_check와 같은 방식).

기준 명세 (Apple II 언어 카드, Sather "Understanding the Apple II" 5장):
  * RAM 읽기 = A0 XNOR A1 ($C080/$C083/$C088/$C08B = RAM, $C081/$C082/$C089/$C08A = ROM)
  * 홀수 주소를 **읽으면** PRE-WRITE가 서고, PRE-WRITE가 선 상태에서 홀수 주소를 다시 읽으면 WRITE ENABLE이 섬
  * 짝수 주소 접근(읽기·쓰기)은 PRE-WRITE와 WRITE ENABLE을 모두 끔
  * 홀수 주소에 **쓰기**는 PRE-WRITE를 끄고 WRITE ENABLE은 그대로 둠
같은 접근 순서를 무작위로 대량 만들어 두 모델의 상태를 접근마다 비교한다.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gal16v8_check import load_jed  # noqa: E402

COL = {2: 0, 3: 4, 4: 8, 5: 12, 6: 16, 7: 20, 8: 24, 9: 28}
OLMC = {19 - i: i for i in range(8)}


def gal_outputs(fz, ins):
    """ins: {gal pin: 0/1} for pins 2-9 -> (O1, O2, O3, O4) on pins 12-15."""
    res = []
    for pin in (12, 13, 14, 15):
        o, acc = OLMC[pin], 0
        for t in range(8):
            row = o * 8 + t
            if not fz[2128 + row]:
                continue
            if any(fz[row * 32 + 2 * p] == 0 and fz[row * 32 + 2 * p + 1] == 0 for p in range(16)):
                continue
            term = 1
            for p, c in COL.items():
                if fz[row * 32 + c] == 0:
                    term &= ins[p]
                if fz[row * 32 + c + 1] == 0:
                    term &= 1 - ins[p]
            acc |= term
        res.append(acc if fz[2048 + o] == 1 else 1 - acc)
    return res


def board_step(fz, q, addr, read):
    """One access to $C08x by the main 6502; q = [1Q, 2Q, 3Q, 4Q]."""
    a0, a1, a3 = addr & 1, (addr >> 1) & 1, (addr >> 3) & 1
    ins = {2: 0, 3: 0, 4: q[1], 5: a0, 6: 1 if read else 0, 7: a1, 8: 0, 9: q[0]}  # A13=A12=0, NAND=0 at $Cxxx
    o1, o2, o3, o4 = gal_outputs(fz, ins)
    assert o4 == 1, '$C08x must decode as $Cxxx'
    return [o1, o2, o3, a3]


def spec_step(s, addr, read):
    pre, we, ram, bank = s
    odd = addr & 1
    if not odd:
        pre, we = 0, 0
    elif read:
        we = 1 if pre else we
        pre = 1
    else:
        pre = 0
    ram = 1 if ((addr & 1) == ((addr >> 1) & 1)) else 0
    return [pre, we, ram, (addr >> 3) & 1]


def main():
    fz = load_jed(sys.argv[1] if len(sys.argv) > 1 else 'gal/U50.jed')
    rnd = random.Random(1)
    diffs, steps = [], 0
    for seq in range(2000):
        q = [0, 0, 0, 0]
        s = [0, 0, 0, 0]
        for _ in range(12):
            addr = rnd.randrange(16)
            read = rnd.random() < 0.8
            q = board_step(fz, q, addr, read)
            s = spec_step(s, addr, read)
            steps += 1
            if q != s and len(diffs) < 10:
                diffs.append((seq, '$C08%X %s' % (addr, 'read' if read else 'write'), q, s))
    print('accesses simulated: %d' % steps)
    if diffs:
        print('differences (board [1Q,2Q,3Q,4Q] vs spec):')
        for d in diffs:
            print('  ', d)
    # the classic sequences
    for name, seq in (('LDA $C083 x2 (RAM read + write)', [(3, 1), (3, 1)]),
                      ('LDA $C081 x2 (ROM read + RAM write)', [(1, 1), (1, 1)]),
                      ('LDA $C080 (RAM read, no write)', [(0, 1)]),
                      ('LDA $C082 (ROM, no write)', [(2, 1)]),
                      ('STA $C083 x2 (writes do not enable)', [(3, 0), (3, 0)]),
                      ('LDA $C08B x2 (bank 1 RAM + write)', [(0xB, 1), (0xB, 1)])):
        q = [0, 0, 0, 0]
        for a, r in seq:
            q = board_step(fz, q, a, r)
        print('  %-38s -> pre-write %d, write enable %d, RAM read %d, bank1 %d' % (name, *q))
    print('RESULT:', 'GAL + U49 behave as the Apple language card' if not diffs else 'DIFFERS from the spec')
    return 0 if not diffs else 1


if __name__ == '__main__':
    sys.exit(main())
