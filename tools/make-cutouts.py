#!/usr/bin/env python3
"""PENTO VEHICLES — 乗り物の切り抜き（パーク用の透過 WebP）を作る。

    python3 tools/make-cutouts.py            # assets/cutouts/*.webp を作り直す
    python3 tools/make-cutouts.py --check    # 既存ファイルの透過率だけ確認する

写真はすべて AI 生成の「スタジオ風」画像で、背景は滑らかなグラデーション
（白〜青灰）。1枚ずつ写っている21種は背景のビネットが強く、コンタクトシート
（remaining-1〜5 / new-vehicles-sheet / air-sea-space-sheet）はほぼ平坦な
グレー。そこで2通りのマスクを作り、足し合わせてから縁を柔らかくする。

  A. 外周からのフラッドフィル（平坦な背景のシート用。境界が正確）
  B. 背景の多項式モデルとの色差マット（ビネットのある単体写真用。
     車体の下部や白い部分が欠けない）

どちらも外周2〜3px に入っている暗い枠線を避けて種を置くのが要点。
最後に穴（窓・淡いパネル）を埋め、輪郭だけ半透明にして WebP（透過）で保存する。

画像を差し替えたらこのスクリプトを流し、`assets/cutouts/` を更新すること。
"""

import json
import os
import re
import sys
from collections import deque

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTO_DIR = os.path.join(ROOT, 'assets', 'photos')
OUT_DIR = os.path.join(ROOT, 'assets', 'cutouts')
MAX_SIDE = 420


# ---------------------------------------------------------------- data.js 解析
def load_vehicle_map():
    src = open(os.path.join(ROOT, 'data.js'), encoding='utf8').read()
    sheet = re.search(r"const PHOTO_SHEET_IDS=\[(.*?)\];", src, re.S).group(1)
    nine = re.search(r"const PHOTO_NINE_IDS=\[(.*?)\];", src, re.S).group(1)
    extra = re.search(r"const EXTRA_50=\[(.*?)\n\];", src, re.S).group(1)
    ids = lambda s: re.findall(r"'([^']+)'", s)
    sheet_ids, nine_ids = ids(sheet), ids(nine)
    final_ids = re.findall(r'\[\s*"([a-z0-9]+)"', extra)
    raw = re.search(r"const RAW=\[(.*?)\n\];", src, re.S).group(1)
    # RAW holds the first 50 vehicles; EXTRA_50 is pushed onto it in data.js.
    all_ids = re.findall(r"\['([a-z0-9]+)',", raw) + final_ids
    veh = []
    for vid in all_ids:
        veh.append({
            'id': vid,
            'sheet': sheet_ids.index(vid) if vid in sheet_ids else -1,
            'nine': nine_ids.index(vid) if vid in nine_ids else -1,
            'final': final_ids.index(vid) if vid in final_ids else -1,
        })
    if len(veh) != 100:
        raise SystemExit(f'data.js: expected 100 vehicles, found {len(veh)}')
    return veh


FINAL_SHEETS = {1: 'remaining-1', 2: 'remaining-2', 3: 'remaining-3', 4: 'remaining-4', 5: 'remaining-5'}


def source_for(v):
    """Return (photo file stem, crop rect or None)."""
    if v['final'] >= 0:
        i = v['final']
        return FINAL_SHEETS[i // 10 + 1], (i % 10 % 5, (i % 10) // 5, 5, 2)
    if v['nine'] >= 0:
        i = v['nine']
        return 'air-sea-space-sheet', (i % 3, i // 3, 3, 3)
    if v['sheet'] >= 0:
        i = v['sheet']
        return 'new-vehicles-sheet', (i % 4, i // 4, 4, 5)
    return v['id'], None


def load_crop(name, rect, inset=10):
    src = os.path.join(PHOTO_DIR, f'{name}.webp')
    im = Image.open(src).convert('RGB')
    W, H = im.size
    if rect is None:
        return np.array(im)
    cx, cy, cols, rows = rect
    cw, ch = W / cols, H / rows
    x0 = int(round(cx * cw)) + inset
    x1 = int(round((cx + 1) * cw)) - inset
    y0 = int(round(cy * ch)) + inset
    y1 = int(round((cy + 1) * ch)) - inset
    return np.array(im.crop((x0, y0, x1, y1)))


# ------------------------------------------------------------------ マスク生成
def flood_foreground(rgb, tol=12, edge_t=16):
    h, w, _ = rgb.shape
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    G = cv2.magnitude(cv2.Scharr(g, cv2.CV_32F, 1, 0), cv2.Scharr(g, cv2.CV_32F, 0, 1)) / 8.0
    barrier = (G > edge_t).reshape(-1)
    flat = rgb.astype(np.int16).reshape(-1, 3)
    seen = np.zeros(h * w, np.uint8)
    q = deque()
    inset = 3  # skip the dark 1-2px frame the generator leaves at the border
    for x in range(inset, w - inset):
        for y in (inset, h - inset - 1):
            i = y * w + x
            if not barrier[i]:
                seen[i] = 1
                q.append(i)
    for y in range(inset, h - inset):
        for x in (inset, w - inset - 1):
            i = y * w + x
            if not barrier[i] and not seen[i]:
                seen[i] = 1
                q.append(i)
    while q:
        i = q.pop()
        c = flat[i]
        y, x = divmod(i, w)
        for j, ok in ((i - 1, x > 0), (i + 1, x < w - 1), (i - w, y > 0), (i + w, y < h - 1)):
            if ok and not seen[j] and not barrier[j] and np.abs(flat[j] - c).max() <= tol:
                seen[j] = 1
                q.append(j)
    return (~seen.reshape(h, w).astype(bool)).astype(np.uint8)


def bg_model(rgb, band=0.10, iters=4):
    """Smooth (quadratic/cubic) backdrop fitted to the border ring, outliers dropped."""
    h, w, _ = rgb.shape
    yy, xx = np.mgrid[0:h, 0:w]
    xn = xx / (w - 1) * 2 - 1
    yn = yy / (h - 1) * 2 - 1
    X = np.stack([np.ones_like(xn), xn, yn, xn * xn, yn * yn, xn * yn, xn ** 3, yn ** 3], axis=-1).reshape(-1, 8)
    b = max(3, int(round(min(h, w) * band)))
    ring = np.zeros((h, w), bool)
    ring[:b] = ring[-b:] = True
    ring[:, :b] = ring[:, -b:] = True
    sel = ring.reshape(-1)
    Y = rgb.reshape(-1, 3).astype(np.float64)
    mask, coef = sel.copy(), None
    for _ in range(iters):
        coef, *_ = np.linalg.lstsq(X[mask], Y[mask], rcond=None)
        r = np.abs(Y - X @ coef).max(axis=1)
        thr = np.percentile(r[sel], 55)
        nm = sel & (r < thr)
        if nm.sum() < sel.sum() * 0.25:
            break
        mask = nm
    return (X @ coef).reshape(h, w, 3)


def fill_holes(keep):
    h, w = keep.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats((1 - keep).astype(np.uint8), 4)
    holes = np.zeros_like(keep)
    for i in range(1, n):
        x, y, ww, hh, _ = st[i]
        if not (x <= 1 or y <= 1 or x + ww >= w - 1 or y + hh >= h - 1):
            holes[lab == i] = 1
    return keep | holes


def largest(keep, ratio=0.01, minarea=60):
    n, lab, st, _ = cv2.connectedComponentsWithStats(keep, 8)
    out = np.zeros_like(keep)
    big = max(minarea, keep.sum() * ratio)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= big:
            out[lab == i] = 1
    return out


def cut_alpha(rgb):
    h, w, _ = rgb.shape
    fgA = flood_foreground(rgb)
    fgA[:3] = fgA[-3:] = 0
    fgA[:, :3] = fgA[:, -3:] = 0
    fgA = largest(cv2.morphologyEx(fgA, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)))
    model = bg_model(rgb)
    d = np.abs(rgb.astype(np.float64) - model).max(axis=2)
    aB = np.clip((d - 9) / 24.0, 0, 1).astype(np.float32)
    fgB = largest((aB > 0.5).astype(np.uint8))
    keep = largest(((fgA | fgB) > 0).astype(np.uint8), 0.005)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    keep = fill_holes(keep)
    keep[:4] = keep[-4:] = 0
    keep[:, :4] = keep[:, -4:] = 0
    keep = fill_holes(largest(keep, 0.005))
    keep = cv2.erode(keep, np.ones((2, 2), np.uint8))
    alpha = keep.astype(np.float32) * np.where(aB > 0.01, aB, 1.0)
    alpha[cv2.erode(keep, np.ones((5, 5), np.uint8)).astype(bool)] = 1.0
    alpha = alpha * keep.astype(np.float32)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.6)
    alpha = np.clip((alpha - 0.22) / (0.7 - 0.22), 0, 1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.5)
    return (alpha * 255).astype(np.uint8)


def main():
    if '--check' in sys.argv:
        worst = []
        for f in sorted(os.listdir(OUT_DIR)):
            a = np.array(Image.open(os.path.join(OUT_DIR, f)).convert('RGBA'))[..., 3]
            worst.append((round(float((a < 20).mean()), 2), f))
        worst.sort()
        for t, f in worst[:8]:
            print(f'{f}: transparent {t:.0%}')
        print(f'{len(worst)} cut-outs, minimum transparency {worst[0][0]:.0%}')
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    for v in load_vehicle_map():
        name, rect = source_for(v)
        rgb = load_crop(name, rect)
        alpha = cut_alpha(rgb)
        ys, xs = np.where(alpha > 26)
        if len(xs) == 0:
            print('empty mask:', v['id'])
            continue
        img = Image.fromarray(np.dstack([rgb, alpha])[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')
        s = min(1.0, MAX_SIDE / max(img.size))
        if s < 1:
            img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
        img.save(os.path.join(OUT_DIR, f"{v['id']}.webp"), quality=86, method=6)
    print(f'wrote {len(os.listdir(OUT_DIR))} cut-outs to assets/cutouts/')


if __name__ == '__main__':
    main()
