"""2026-11-28 다시 잴 도통 쌍 그림 (U12 창 래치, U48 입력).

한 줄 = 한 쌍. 두 칩을 앞면 기준 사진(202813)에서 잘라 나란히 놓고, 잴 핀만
빨간 원과 "U12 핀 12"처럼 칩·핀 이름으로 표시. 칩마다 핀 번호도 전부 작게 적음.
출력: analysis/recheck_u12_u48.jpg
"""
import csv
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FRONT = os.path.join(ROOT, 'photos/overview/front/202813_front-flat_layout-ref.jpg')
OUT = os.path.join(ROOT, 'analysis/recheck_u12_u48.jpg')

PAIRS = [  # (핀 A, 핀 B, 설명, 기대)
    (('U12', 12), ('U33', 13), '창 래치 D = 메인 A1', '도통'),
    (('U12', 11), ('U24', 15), '창 래치 CLK = U24 Y0', '도통'),
    (('U12', 13), ('U30', 40), '창 래치 /CLR = 6502 리셋', '도통'),
    (('U12', 8), ('U48', 2), '창 래치 /Q = U48 입력', '도통'),
    (('U12', 10), ('U30', 8), '/PRE ↔ +5V  (저항 모드로 Ω 값)', '수 MΩ'),
    (('U48', 13), ('U48', 2), 'U48 같은 칩 안 두 핀', '?'),
    (('U48', 13), ('U48', 3), 'U48 같은 칩 안 두 핀', '?'),
]
S = 3          # 확대 배율
PANEL_H = 420  # 칩 한 장 높이(확대 후)


def font(size):
    for f in ('C:/Windows/Fonts/malgunbd.ttf', 'C:/Windows/Fonts/malgun.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def chip_crop(im, pins, ref, mark):
    pts = {p: xy for (r, p), xy in pins.items() if r == ref}
    xs = [x for x, _ in pts.values()]; ys = [y for _, y in pts.values()]
    x0, x1 = min(xs) - 35, max(xs) + 35
    y0, y1 = min(ys) - 35, max(ys) + 35
    z = im.crop((int(x0), int(y0), int(x1), int(y1)))
    z = z.resize((z.width * S, z.height * S))
    r = PANEL_H / z.height
    z = z.resize((int(z.width * r), PANEL_H))
    k = S * r
    d = ImageDraw.Draw(z)
    n = len(pts)
    for p, (x, y) in pts.items():
        zx, zy = (x - x0) * k, (y - y0) * k
        horiz = (max(xs) - min(xs)) > (max(ys) - min(ys))
        if p == mark:
            d.ellipse([zx - 16, zy - 16, zx + 16, zy + 16], outline='red', width=6)
        txt_col = 'red' if p == mark else 'white'
        off = (0, -40) if horiz and p > n // 2 else (0, 18) if horiz else ((18, -14) if p <= n // 2 else (-48, -14))
        d.text((zx + off[0], zy + off[1]), str(p), fill=txt_col, font=font(26 if p != mark else 30),
               stroke_width=3, stroke_fill='black')
    d.text((8, 6), '%s 핀 %d' % (ref, mark), fill='red', font=font(34), stroke_width=4, stroke_fill='white')
    return z


def main():
    pins = {}
    with open(os.path.join(ROOT, 'data/pins.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pins[(r['ref'], int(r['pin']))] = (float(r['front_x']), float(r['front_y']))
    im = Image.open(FRONT).convert('RGB')
    rows = []
    for i, (a, b, desc, exp) in enumerate(PAIRS, 1):
        za = chip_crop(im, pins, a[0], a[1])
        zb = chip_crop(im, pins, b[0], b[1]) if (a[0] != b[0]) else chip_crop(im, pins, b[0], b[1])
        head = 70
        w = 20 + za.width + 120 + zb.width + 20
        row = Image.new('RGB', (max(w, 1100), head + PANEL_H + 20), 'white')
        d = ImageDraw.Draw(row)
        d.text((20, 12), '%d번:  %s 핀 %d  ↔  %s 핀 %d     (%s, 기대: %s)' % (i, a[0], a[1], b[0], b[1], desc, exp),
               fill='black', font=font(34))
        row.paste(za, (20, head))
        d.text((20 + za.width + 30, head + PANEL_H // 2 - 30), '↔', fill='red', font=font(60))
        row.paste(zb, (20 + za.width + 120, head))
        rows.append(row)
    W = max(r.width for r in rows)
    top = 90
    out = Image.new('RGB', (W, top + sum(r.height + 10 for r in rows)), 'white')
    d = ImageDraw.Draw(out)
    d.text((20, 10), '한 줄에 한 쌍: 빨간 원 두 개를 멀티미터 두 프로브로 재기 (전원 끔, 도통 모드)', fill='black', font=font(34))
    d.text((20, 52), '사진은 앞면, 슬롯이 위쪽인 방향 그대로. 흰 숫자 = 그 칩의 핀 번호', fill='#444444', font=font(28))
    y = top
    for r in rows:
        out.paste(r, (0, y))
        d.line([(0, y + r.height + 4), (W, y + r.height + 4)], fill='#bbbbbb', width=3)
        y += r.height + 10
    out.save(OUT, quality=90)
    print(OUT, out.size)


if __name__ == '__main__':
    main()
