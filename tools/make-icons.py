"""PENTO VEHICLES — 1024 のアイコン原画から Web / iOS 用の各サイズを作る。

    python3 tools/make-icons.py downloads/pento-vehicles-icon-2.png

- iOS App Store の 1024 は透過なし・角丸なし（角丸は iOS 側が付ける）。
- Web 用に 512 / 192 / 180（apple-touch-icon）を書き出す。
- スプラッシュは原画をぼかした全面背景＋中央に角丸アイコン。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
src_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/downloads/pento-vehicles-icon-2.png')

src = Image.open(src_path)
if src.mode in ('RGBA', 'LA', 'P'):
    rgba = src.convert('RGBA')
    flat = Image.new('RGB', rgba.size, (255, 255, 255))
    flat.paste(rgba, (0, 0), rgba)
    src = flat
else:
    src = src.convert('RGB')

# 正方形に中央トリミング（原画が正方形でない場合のみ）
w, h = src.size
if w != h:
    s = min(w, h)
    src = src.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))

icon1024 = src.resize((1024, 1024), Image.LANCZOS)
(ROOT / 'assets/icon').mkdir(parents=True, exist_ok=True)
icon1024.save(ROOT / 'assets/icon/icon-1024.png', optimize=True)
icon1024.save(ROOT / 'icon-1024.png', optimize=True)
icon1024.resize((512, 512), Image.LANCZOS).save(ROOT / 'icon-512.png', optimize=True)
icon1024.resize((192, 192), Image.LANCZOS).save(ROOT / 'icon-192.png', optimize=True)
icon1024.resize((180, 180), Image.LANCZOS).save(ROOT / 'icon-180.png', optimize=True)

# iOS アセット
ios_icon = ROOT / 'ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png'
if ios_icon.parent.exists():
    icon1024.save(ios_icon, optimize=True)

# スプラッシュ（1366 四方・アイコン四隅の色をそのまま拡大したなだらかな背景＋中央アイコン）
N = 1366
c = icon1024.load()
corners = Image.new('RGB', (2, 2))
corners.putpixel((0, 0), c[3, 3])
corners.putpixel((1, 0), c[1020, 3])
corners.putpixel((0, 1), c[3, 1020])
corners.putpixel((1, 1), c[1020, 1020])
bg = corners.resize((N, N), Image.BICUBIC)
size = 320
card = icon1024.resize((size, size), Image.LANCZOS).convert('RGBA')
mask = Image.new('L', (size, size), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=70, fill=255)
shadow = Image.new('RGBA', bg.size, (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle(
    ((N - size) // 2, (N - size) // 2 + 9, (N + size) // 2, (N + size) // 2 + 9),
    radius=70, fill=(23, 59, 80, 60))
shadow = shadow.filter(ImageFilter.GaussianBlur(16))
splash = bg.convert('RGBA')
splash.alpha_composite(shadow)
splash.paste(card, ((N - size) // 2, (N - size) // 2), mask)
splash = splash.convert('RGB')
for name in ('splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png'):
    splash.save(ROOT / 'assets/icon' / name, optimize=True)
    target = ROOT / 'ios/App/App/Assets.xcassets/Splash.imageset' / name
    if target.parent.exists():
        splash.save(target, optimize=True)

print('icon 1024/512/192/180 + splash written from', src_path)
