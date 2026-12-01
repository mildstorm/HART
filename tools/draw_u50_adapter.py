# -*- coding: utf-8 -*-
"""U50 어댑터 배선 그림 (82S129 DIP-16 자리 ↔ ATF16V8B DIP-20).

    python tools/draw_u50_adapter.py      → analysis/u50_adapter_wiring.png

배선표는 docs/18 3.1과 같음 (아래 WIRES). 가운데는 핀끼리 곧은 선으로 잇는 그림,
위쪽 작은 그림은 두 칩을 위에서 본 핀 번호 위치(노치 위).
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'analysis', 'u50_adapter_wiring.png')

# 82S129 pin -> (GAL pin, signal on the HART board, colour)
WIRES = [
    (5, 2, 'A0 = 버퍼 A13 (U33-7)', '#d62728'),
    (6, 3, 'A1 = 버퍼 A12 (슬롯 14)', '#ff7f0e'),
    (7, 4, 'A2 = U49 2Q', '#a6a600'),
    (4, 5, 'A3 = 메인 A0 (U33-3)', '#2ca02c'),
    (3, 6, 'A4 = 버퍼 R/W (U33-11)', '#17becf'),
    (2, 7, 'A5 = 메인 A1 (U33-13)', '#1f77b4'),
    (1, 8, 'A6 = NAND(A15,A14) (U34-3)', '#9467bd'),
    (15, 9, 'A7 = U49 1Q', '#e377c2'),
    (12, 12, 'O1 → U49 1D', '#8c564b'),
    (11, 13, 'O2 → U49 2D', '#555555'),
    (10, 14, 'O3 → U49 3D', '#138d75'),
    (9, 15, 'O4 → U22 G1', '#c0392b'),
    (16, 20, '+5V', '#e31a1c'),
    (8, 10, 'GND', '#000000'),
]
PROM_SIG = {p: (s, c) for p, g, s, c in WIRES}
PROM_SIG[13] = ('/CE1 — 연결 안 함', '#888888')
PROM_SIG[14] = ('/CE2 — 연결 안 함', '#888888')
GAL_NOTE = {1: ('GND에 묶음 (안 쓰는 입력)', '#000000'), 11: ('GND에 묶음 (안 쓰는 입력)', '#000000')}
for p in (16, 17, 18, 19):
    GAL_NOTE[p] = ('연결 안 함! (늘 High 출력)', '#c0392b')


def font(size, bold=False):
    n = 'C:/Windows/Fonts/malgunbd.ttf' if bold else 'C:/Windows/Fonts/malgun.ttf'
    return ImageFont.truetype(n, size) if os.path.exists(n) else ImageFont.load_default()


def small_dip(d, x, y, n, title):
    rows, pitch, w = n // 2, 20, 70
    h = rows * pitch + 16
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill='#2b2b2b')
    d.pieslice([x + w / 2 - 9, y - 9, x + w / 2 + 9, y + 9], 0, 180, fill='white')
    for i in range(rows):
        py = y + 16 + i * pitch
        d.text((x - 6, py), str(i + 1), fill='black', font=font(13), anchor='rm')
        d.text((x + w + 6, py), str(n - i), fill='black', font=font(13), anchor='lm')
    d.text((x + w / 2, y + h + 14), title, fill='black', font=font(15, True), anchor='mm')


def main():
    W, H = 1500, 1290
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.text((40, 22), 'U50 어댑터 배선: 82S129 자리(DIP-16) ↔ ATF16V8B(DIP-20)', fill='black', font=font(30, True))
    d.text((40, 66), '왼쪽 열 = 보드 U50 소켓에 꽂히는 아래쪽 수놈 핀(82S129 핀 번호). 오른쪽 열 = 위에 얹는 GAL 소켓 핀. '
                     '같은 색 선끼리 전선 한 가닥.', fill='#333333', font=font(18))
    small_dip(d, 1170, 640, 16, '82S129 (위에서, 노치 위)')
    small_dip(d, 1350, 630, 20, 'GAL (위에서)')

    top, pitch = 150, 44
    lx, rx = 470, 820
    lp = {p: (lx, top + (p - 1) * pitch) for p in range(1, 17)}
    rp = {p: (rx, top + (p - 1) * pitch) for p in range(1, 21)}
    d.text((lx, top - 40), '82S129 자리', fill='black', font=font(20, True), anchor='mm')
    d.text((rx, top - 40), 'GAL', fill='black', font=font(20, True), anchor='mm')
    for p, (x, y) in lp.items():
        d.rounded_rectangle([x - 26, y - 15, x + 26, y + 15], 6, fill='#2b2b2b')
        d.text((x, y), str(p), fill='white', font=font(18, True), anchor='mm')
        s, c = PROM_SIG[p]
        d.text((x - 40, y), s, fill=c, font=font(17, True), anchor='rm')
    for p, (x, y) in rp.items():
        d.rounded_rectangle([x - 26, y - 15, x + 26, y + 15], 6, fill='#2b2b2b')
        d.text((x, y), str(p), fill='white', font=font(18, True), anchor='mm')
        if p in GAL_NOTE:
            s, c = GAL_NOTE[p]
            d.text((x + 40, y), s, fill=c, font=font(17, True), anchor='lm')
    for pp, gp, s, c in WIRES:
        a, b = lp[pp], rp[gp]
        d.line([(a[0] + 26, a[1]), (b[0] - 26, b[1])], fill=c, width=4)
    # GAL 1 and 11 tie to GAL 10 (GND)
    for gp in (1, 11):
        a, b = rp[gp], rp[10]
        xx = rx + 26 + 290
        d.line([(rx + 26, a[1]), (rx + 34, a[1])], fill='black', width=3)
    d.text((40, top + 21 * pitch - 10),
           'GAL 1·11번은 GAL 10번(GND)에 짧은 선으로 묶음. GAL 16–19번은 반드시 비워 둠(출력이라 GND에 묶으면 단락).',
           fill='#c0392b', font=font(18, True))
    d.text((40, top + 21 * pitch + 26),
           '82S129 13·14번(/CE)은 보드에서 이미 GND라 어댑터 쪽 핀은 꽂히기만 하고 아무 데도 잇지 않음.',
           fill='#333333', font=font(18))
    d.text((40, top + 21 * pitch + 62),
           '만든 뒤 전원 넣기 전: GAL 10 ↔ 아래 핀 8, GAL 20 ↔ 아래 핀 16 도통, GAL 20 ↔ GAL 10 불통. '
           '그다음 어댑터째 82S129로 읽어 rom/U50_1.bin과 256칸 비교.', fill='#333333', font=font(18))
    d.text((40, top + 21 * pitch + 98),
           '만능기판 아래면에서 납땜하면 좌우가 뒤집혀 보이니, 핀 번호는 위에서 본 그림(오른쪽 작은 칩 그림)으로 맞출 것.',
           fill='#333333', font=font(18))
    im.save(OUT)
    print(OUT)


if __name__ == '__main__':
    main()


