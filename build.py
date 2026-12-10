from pathlib import Path
import base64, json
p = Path(__file__).parent
OUT = 'PENTO-VEHICLES-v0.4.0.html'
s = (p / 'index.html').read_text().replace('<link rel="stylesheet" href="style.css">', '<style>' + (p / 'style.css').read_text() + '</style>')
photos = {f.stem: 'data:image/webp;base64,' + base64.b64encode(f.read_bytes()).decode() for f in (p / 'assets/photos').glob('*.webp')}
cuts = {f.stem: 'data:image/webp;base64,' + base64.b64encode(f.read_bytes()).decode() for f in (p / 'assets/cutouts').glob('*.webp')}
s = s.replace('<script src="app.js"></script>', '<script>window.PHOTO_DATA=' + json.dumps(photos) + ';</script><script>window.CUTOUT_DATA=' + json.dumps(cuts) + ';</script><script src="app.js"></script>')
for f in (p / 'assets/fonts').glob('*.woff2'):
    s = s.replace(f'url(\'assets/fonts/{f.name}\')', 'url(data:font/woff2;base64,' + base64.b64encode(f.read_bytes()).decode() + ')')
s = s.replace('<script src="assets/vendor/three.min.js"></script>', '<script>' + (p / 'assets/vendor/three.min.js').read_text() + '</script>')
for n in ('data.js', 'engine.js', 'pure.js', 'locales.js', 'progression.js', 'pro.js', 'park3d.js', 'app.js'):
    s = s.replace(f'<script src="{n}"></script>', '<script>' + (p / n).read_text() + '</script>')
start = s.index('<script>if("serviceWorker"')
s = s[:start] + s[start:].replace('if("serviceWorker" in navigator && location.protocol.startsWith("http"))', 'if("serviceWorker" in navigator && !location.protocol.startsWith("file") && !location.href.includes("PENTO-VEHICLES-v"))')
(p / OUT).write_text(s)
print('wrote', OUT, len(s), 'chars')
