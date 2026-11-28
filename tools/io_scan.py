# -*- coding: utf-8 -*-
"""HART 롬이 접근하는 I/O 주소 목록 (재귀 하강 역어셈블, 실행 경로만).

    python tools/io_scan.py            disasm/io_access.txt 생성

메인 6502 (U45 + U46):
  보통 배치  $C100-$CFFF = U45 앞 4KB, $D000-$DFFF = U45 뒤 4KB, $E000-$FFFF = U46
  HART 창    $C100-$DFFF = U45 앞 4KB (같은 4KB가 $C000·$D000 두 곳), $E000 = U68(RAM), $F000 = U46 뒤
  U45 앞 4KB 코드에서 $D000-$DFFF로 가는 JSR/JMP는 두 배치 모두로 따라감(창 상태는 정적으로 모름).
U64 (U65): $C000-$DFFF, $E000-$FFFF 미러.

기록: 절대 주소 접근(abs/abx/aby/BIT/JMP-ind 제외)의 대상 주소, 읽기·쓰기·RMW, 인덱스 여부, 명령 위치.
간접 접근 (zp),Y·(zp,X)는 대상 주소를 모르므로 따로 셈. 표(RTS 디스패치 등)로만 가는 코드는
진입점을 직접 넣어야 함 (ENTRY_* 참고).
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from disasm6502 import OPS, MODES  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
WRITE = {'STA', 'STX', 'STY'}
RMW = {'ASL', 'LSR', 'ROL', 'ROR', 'INC', 'DEC'}


def rom(name):
    return open(os.path.join(ROOT, 'rom', name), 'rb').read()


U45, U46, U65 = rom('U45_CD8.bin'), rom('U46_EF5.bin'), rom('U65_VD5.bin')


def main_view(window):
    m = {}
    for a in range(0xC100, 0xD000):
        m[a] = U45[a - 0xC000]
    if window:
        for a in range(0xD000, 0xE000):
            m[a] = U45[a - 0xD000]
        for a in range(0xF000, 0x10000):
            m[a] = U46[a - 0xE000]
    else:
        for a in range(0xD000, 0xE000):
            m[a] = U45[a - 0xC000]
        for a in range(0xE000, 0x10000):
            m[a] = U46[a - 0xE000]
    return m


def u64_view():
    m = {}
    for a in range(0xC000, 0xE000):
        m[a] = U65[a - 0xC000]
        m[a + 0x2000] = U65[a - 0xC000]
    return m


def word(m, a):
    if a in m and a + 1 in m:
        return m[a] | (m[a + 1] << 8)
    return None


def descend(views, entries, is_io):
    """views: {name: memory}; entries: [(view, addr)]. Returns accesses and visited."""
    seen = set()
    todo = list(entries)
    acc = defaultdict(lambda: {'r': 0, 'w': 0, 'rmw': 0, 'idx': set(), 'pcs': set()})
    indirect = defaultdict(int)
    illegal = set()
    while todo:
        v, pc = todo.pop()
        m = views[v]
        while (v, pc) not in seen and pc in m:
            seen.add((v, pc))
            op = m[pc]
            if op not in OPS:
                illegal.add((v, pc, op))
                break
            name, mode = OPS[op]
            n = MODES[mode]
            arg = word(m, pc + 1) if n == 3 else (m.get(pc + 1) if n == 2 else None)
            nxt = pc + n
            # zp counts too: U64 has no RAM, its $0000-$00FF is the latch area
            if mode in ('abs', 'abx', 'aby', 'zp', 'zpx', 'zpy') and name not in ('JMP', 'JSR') \
                    and arg is not None and is_io(arg):
                a = acc[arg]
                a['w' if name in WRITE else 'rmw' if name in RMW else 'r'] += 1
                if mode not in ('abs', 'zp'):
                    a['idx'].add(mode[-1].upper())
                a['pcs'].add('%s:$%04X' % (v, pc))
            if mode in ('izx', 'izy'):
                indirect['%s %s' % (name, mode)] += 1
            if name in ('JSR', 'JMP') and mode == 'abs':
                tgts = [(v, arg)]
                # U45 front-4KB code may jump into the window copy at $D000
                if v in ('main', 'win') and 0xD000 <= arg < 0xE000 and 0xC100 <= pc < 0xD000:
                    tgts = [('main', arg), ('win', arg)]
                if v == 'win' and arg >= 0xE000 and arg < 0xF000:
                    tgts = []  # U68 RAM (drawing routine copied from U65), not ROM code
                todo.extend(tgts)
                if name == 'JMP':
                    break
            elif name == 'JMP':  # indirect
                break
            elif mode == 'rel':
                off = arg - 256 if arg >= 128 else arg
                todo.append((v, nxt + off))
            elif name in ('RTS', 'RTI', 'BRK'):
                break
            pc = nxt
    return acc, indirect, illegal, seen


def applesoft_dispatch(m):
    """Applesoft statement table at $D000 (addr-1, tokens $80-...), function table at $D080."""
    out = []
    for base, count in ((0xD000, 0x2A), (0xD080, 0x18)):
        for k in range(count):
            w = word(m, base + 2 * k)
            if w and 0xD000 <= w + 1 < 0x10000:
                out.append(w + (1 if base == 0xD000 else 0))
    return out


MAIN_IO = lambda a: 0xC000 <= a <= 0xC0FF or a == 0xCFFF  # noqa: E731
U64_IO = lambda a: a < 0x4000 or 0x8000 <= a < 0xC000  # noqa: E731  (U68 $4000-$7FFF listed apart)
U64_U68 = lambda a: 0x4000 <= a < 0x8000  # noqa: E731


def fmt(acc, names):
    lines = []
    for a in sorted(acc):
        x = acc[a]
        kind = '/'.join(k for k in ('r', 'w', 'rmw') if x[k])
        idx = (',' + ''.join(sorted(x['idx']))) if x['idx'] else ''
        lines.append('  $%04X%-3s %-6s %3d회  %-14s %s' % (
            a, idx, kind, x['r'] + x['w'] + x['rmw'], names.get(a, ''),
            ' '.join(sorted(x['pcs']))[:90]))
    return lines


def main():
    from disasm6502 import APPLE_IO, U64_SYMS
    names = dict(APPLE_IO)
    names.update({0xC000: 'KBD/창끔(A1=0)', 0xC001: 'KBD/창끔', 0xC002: 'KBD/창켬(A1=1)', 0xC003: 'KBD/창켬'})
    views = {'main': main_view(False), 'win': main_view(True)}
    m = views['main']
    entries = [('main', w) for w in (word(m, 0xFFFC), word(m, 0xFFFE))]
    entries += [('main', a) for a in (0xC300, 0xC600, 0xC700, 0xC703, 0xC726, 0xC800, 0xE000, 0xFF65, 0xFDED, 0xFD0C)]
    entries += [('main', a) for a in applesoft_dispatch(m)]
    acc, ind, ill, seen = descend(views, entries, MAIN_IO)
    out = ['# HART 롬 I/O 접근 목록 (tools/io_scan.py, 재귀 하강: 실제로 도달하는 코드만)', '']
    out.append('## 메인 6502 (U45·U46): $C000-$C0FF, $CFFF')
    out.append('  주소[,X/Y] 종류  횟수  이름  명령 위치(main = 보통 배치, win = HART 창 켠 배치)')
    out += fmt(acc, names)
    out.append('  간접 접근 (대상 주소 정적으로 모름): ' + ', '.join('%s %d' % kv for kv in sorted(ind.items())))
    out.append('  도달한 코드 바이트(명령 시작): main %d, win %d' % (
        sum(1 for v, _ in seen if v == 'main'), sum(1 for v, _ in seen if v == 'win')))
    if ill:
        out.append('  비공식 명령 바이트를 만난 곳 (데이터로 흘러간 경로일 수 있음): ' +
                   ' '.join('%s:$%04X=%02X' % t for t in sorted(ill))[:400])
    v64 = {'u64': u64_view()}
    m64 = v64['u64']
    e64 = [('u64', w) for w in (word(m64, 0xFFFA), word(m64, 0xFFFC), word(m64, 0xFFFE)) if w]
    acc64, ind64, ill64, seen64 = descend(v64, e64, lambda a: U64_IO(a) or U64_U68(a))
    io64 = {a: x for a, x in acc64.items() if U64_IO(a)}
    u68 = {a: x for a, x in acc64.items() if U64_U68(a)}
    out += ['', '## U64 (U65): 래치·키보드·스위치 ($0000-$3FFF, $8000-$BFFF)']
    out += fmt(io64, U64_SYMS)
    out.append('  U68 ($4000-$7FFF) 절대 주소 접근: %d곳, 범위 $%04X-$%04X' % (
        len(u68), min(u68) if u68 else 0, max(u68) if u68 else 0))
    out.append('  간접 접근: ' + ', '.join('%s %d' % kv for kv in sorted(ind64.items())))
    out.append('  도달한 명령 수: %d' % len(seen64))
    if ill64:
        out.append('  비공식 명령 바이트를 만난 곳: ' + ' '.join('$%04X=%02X' % (p, o) for _, p, o in sorted(ill64))[:400])
    path = os.path.join(ROOT, 'disasm', 'io_access.txt')
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
