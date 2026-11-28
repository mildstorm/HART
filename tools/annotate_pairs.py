"""도통 측정 쌍 그림: 한 줄 = 한 쌍, 두 칩을 나란히, 잴 핀만 빨간 원.

    python tools/annotate_pairs.py OUT.jpg "U12-5 U48-3 설명|기대" "U12-6 U48-3 설명|기대" ...

칩은 앞면 기준 사진(photos/overview/front/202813…)에서 data/pins.csv 좌표로 자름.
흰 숫자 = 그 칩의 실제 핀 번호. 같은 칩 두 핀이면 한 장만 그림.
"""
import csv
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FRONT = os.path.join(ROOT, 'photos/overview/front/202813_front-flat_layout-ref.jpg')
S = 3
PANEL_H = 420


def font(size):
    for f in ('C:/Windows/Fonts/malgunbd.ttf', 'C:/Windows/Fonts/malgun.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def chip_crop(im, pins, ref, marks):
    pts = {p: xy for (r, p), xy in pins.items() if r == ref}
    xs = [x for x, _ in pts.values()]; ys = [y for _, y in pts.values()]
    x0, x1 = min(xs) - 35, max(xs) + 35
    y0, y1 = min(ys) - 35, max(ys) + 35
    z = im.crop((int(x0), int(y0), int(x1), int(y1)))
    r = PANEL_H / (z.height * S)
    k = S * r
    z = z.resize((int(z.width * k), PANEL_H))
    d = ImageDraw.Draw(z)
    n = len(pts)
    horiz = (max(xs) - min(xs)) > (max(ys) - min(ys))
    for p, (x, y) in pts.items():
        zx, zy = (x - x0) * k, (y - y0) * k
        hit = p in marks
        if hit:
            d.ellipse([zx - 16, zy - 16, zx + 16, zy + 16], outline='red', width=6)
        off = (0, -40) if horiz and p > n // 2 else (0, 18) if horiz else ((18, -14) if p <= n // 2 else (-48, -14))
        d.text((zx + off[0], zy + off[1]), str(p), fill='red' if hit else 'white', font=font(30 if hit else 26),
               stroke_width=3, stroke_fill='black')
    d.text((8, 6), '%s 핀 %s' % (ref, ', '.join(str(m) for m in marks)), fill='red', font=font(34),
           stroke_width=4, stroke_fill='white')
    return z


def parse(arg):
    spec, _, rest = arg.partition(' ')
    spec2, _, rest = rest.partition(' ')
    desc, _, exp = rest.partition('|')
    a = spec.split('-'); b = spec2.split('-')
    return (a[0], int(a[1])), (b[0], int(b[1])), desc.strip(), exp.strip()


def main():
    out_path, pairs = sys.argv[1], [parse(a) for a in sys.argv[2:]]
    pins = {}
    with open(os.path.join(ROOT, 'data/pins.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pins[(r['ref'], int(r['pin']))] = (float(r['front_x']), float(r['front_y']))
    im = Image.open(FRONT).convert('RGB')
    rows = []
    for i, (a, b, desc, exp) in enumerate(pairs, 1):
        head = 70
        if a[0] == b[0]:
            panels = [chip_crop(im, pins, a[0], [a[1], b[1]])]
        else:
            panels = [chip_crop(im, pins, a[0], [a[1]]), chip_crop(im, pins, b[0], [b[1]])]
        w = 20 + sum(p.width for p in panels) + 120 * (len(panels) - 1) + 20
        row = Image.new('RGB', (max(w, 1100), head + PANEL_H + 20), 'white')
        d = ImageDraw.Draw(row)
        d.text((20, 12), '%d번:  %s 핀 %d  ↔  %s 핀 %d     (%s%s)' % (
            i, a[0], a[1], b[0], b[1], desc, (', 기대: ' + exp) if exp else ''), fill='black', font=font(32))
        x = 20
        for j, p in enumerate(panels):
            row.paste(p, (x, head))
            x += p.width
            if j == 0 and len(panels) == 2:
                d.text((x + 30, head + PANEL_H // 2 - 30), '↔', fill='red', font=font(60))
                x += 120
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
    out.save(out_path, quality=90)
    print(out_path, out.size)


if __name__ == '__main__':
    main()
