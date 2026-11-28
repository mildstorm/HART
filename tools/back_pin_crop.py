"""뒷면 확대 사진에서 칩 핀 위치를 패드에 맞춰(밝은 납땜 패드로 위치 보정) 자르고 표시.

    python tools/back_pin_crop.py OUT.jpg CHIP[:pin,pin...] [CHIP[:pins] ...]

첫 칩이 가장 크게 보이는 정합 사진(data/back_*_registration.json)을 고르고,
각 칩마다 ±1.5핀 범위에서 핀 자리의 밝기 합이 최대가 되는 이동량으로 보정한다
(정합이 핀 하나만큼 어긋나는 사진이 있어서). 강조 핀은 빨간 원과 "칩-핀" 글자.
"""
import csv
import json
import os
import sys

import cv2
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SETS = [('back_zoom_registration.json', 'photos/zoom/back', 'H_photo_to_scan'),
        ('back_sweep_20261109_registration.json', 'photos/zoom/back/sweep_20261109', 'H'),
        ('back_reshoot_20261109_registration.json', 'photos/zoom/back/reshoot_20261109', 'H'),
        ('back_edge_20261109_registration.json', 'photos/zoom/back/edge_20261109', 'H')]


def load_pins():
    pins = {}
    with open(os.path.join(ROOT, 'data/pins.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pins.setdefault(r['ref'], {})[int(r['pin'])] = (float(r['back_x']), float(r['back_y']))
    return pins


def photos():
    for jf, d, key in SETS:
        j = json.load(open(os.path.join(ROOT, 'data', jf), encoding='utf-8'))
        for name, v in j.get('photos', j).items():
            if isinstance(v, dict) and key in v and v.get('reliable') is not False:
                p = os.path.join(ROOT, d, name)
                if os.path.exists(p):
                    yield p, np.linalg.inv(np.array(v[key]))


def project(Hi, pts):
    return cv2.perspectiveTransform(np.array([pts], np.float32), Hi)[0]


def pad_centres(gray):
    """Bright solder pads: threshold, then blob centres of pad-sized blobs."""
    th = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 101, -25)
    th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, _, st, cen = cv2.connectedComponentsWithStats(th)
    return np.array([cen[i] for i in range(1, n) if 150 < st[i, cv2.CC_STAT_AREA] < 6000], np.float32)


def snap(gray, pts, pads):
    """Shift the chip's projected pins so they land on detected pads: try every
    shift that puts some pin on some nearby pad, keep the one with the most pins
    within a third of the pitch of a pad (ties: smallest mean distance)."""
    d = float(np.min(np.linalg.norm(np.diff(pts, axis=0), axis=1))) if len(pts) > 1 else 40.0
    near = pads[(pads[:, 0] > pts[:, 0].min() - 3 * d) & (pads[:, 0] < pts[:, 0].max() + 3 * d) &
                (pads[:, 1] > pts[:, 1].min() - 3 * d) & (pads[:, 1] < pts[:, 1].max() + 3 * d)]
    if len(near) == 0:
        return pts
    best, key = np.zeros(2, np.float32), (-1, 0)
    for p in pts:
        for q in near:
            sh = q - p
            if np.hypot(*sh) > 2 * d:
                continue
            moved = pts + sh
            dist = np.min(np.linalg.norm(moved[:, None, :] - near[None, :, :], axis=2), axis=1)
            k = (int((dist < d / 3).sum()), -float(dist.mean()))
            if k > key:
                key, best = k, sh
    return pts + best


def main():
    out = sys.argv[1]
    overview = out.endswith('@ov') or '--overview' in sys.argv
    if overview:
        out = out.replace('@ov', '')
    specs = []
    for a in sys.argv[2:]:
        if a == '--overview':
            continue
        ref, _, pl = a.partition(':')
        specs.append((ref, [int(p) for p in pl.split(',')] if pl else []))
    pins = load_pins()
    first = specs[0][0]
    fp = [pins[first][k] for k in sorted(pins[first])]
    best = None
    cands = photos()
    if overview:  # the whole-board back reference (lower resolution, every chip at once)
        cands = [(os.path.join(ROOT, 'photos/overview/back/203240_back-flat_registration-ref.jpg'), np.eye(3))]
    for path, Hi in cands:
        im_h, im_w = cv2.imread(path, cv2.IMREAD_REDUCED_GRAYSCALE_2).shape
        im_h, im_w = im_h * 2, im_w * 2
        allp = np.concatenate([project(Hi, [pins[r][k] for k in sorted(pins[r])]) for r, _ in specs])
        if (allp[:, 0] > 0).all() and (allp[:, 0] < im_w).all() and (allp[:, 1] > 0).all() and (allp[:, 1] < im_h).all():
            p = project(Hi, fp)
            span = np.ptp(p[:, 0]) + np.ptp(p[:, 1])
            if best is None or span > best[0]:
                best = (span, path, Hi)
    if best is None:
        print('no single photo covers', [r for r, _ in specs]); return
    _, path, Hi = best
    im = cv2.imread(path)
    gray = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    pads = pad_centres(gray)
    allpts = []
    for ref, hl in specs:
        keys = sorted(pins[ref])
        p = snap(gray, project(Hi, [pins[ref][k] for k in keys]), pads)
        for k, (x, y) in zip(keys, p):
            hit = k in hl
            cv2.circle(im, (int(x), int(y)), 14 if hit else 6, (0, 0, 255) if hit else (0, 255, 255), 3 if hit else 2)
            cv2.putText(im, '%s-%d' % (ref[1:], k) if hit or k == 1 else str(k), (int(x) + 12, int(y) - 10),
                        0, 0.9 if hit else 0.6, (0, 0, 255) if hit else (0, 255, 255), 2)
            allpts.append((x, y))
    a = np.array(allpts)
    m = 120
    x0, y0 = int(max(0, a[:, 0].min() - m)), int(max(0, a[:, 1].min() - m))
    x1, y1 = int(min(im.shape[1], a[:, 0].max() + m)), int(min(im.shape[0], a[:, 1].max() + m))
    c = im[y0:y1, x0:x1]
    s = 1400 / max(c.shape[:2])
    cv2.imwrite(out, cv2.resize(c, None, fx=s, fy=s))
    print(out, os.path.relpath(path, ROOT))


if __name__ == '__main__':
    main()
