from pathlib import Path
import base64, json
p = Path(__file__).parent
s = (p / 'index.html').read_text().replace('<link rel="stylesheet" href="style.css">', '<style>' + (p / 'style.css').read_text() + '</style>')
photos = {f.stem: 'data:image/webp;base64,' + base64.b64encode(f.read_bytes()).decode() for f in (p / 'assets/photos').glob('*.webp')}
s = s.replace('<script src="app.js"></script>', '<script>window.PHOTO_DATA=' + json.dumps(photos) + ';</script><script src="app.js"></script>')
for n in ('data.js', 'engine.js', 'app.js'):
    s = s.replace(f'<script src="{n}"></script>', '<script>' + (p / n).read_text() + '</script>')
start = s.index('<script>if("serviceWorker"')
s = s[:start] + s[start:].replace('if("serviceWorker" in navigator && location.protocol.startsWith("http"))', 'if("serviceWorker" in navigator && !location.protocol.startsWith("file") && !location.href.includes("PENTO-VEHICLES-v"))')
(p / 'PENTO-VEHICLES-v0.2.1.html').write_text(s)
print('wrote PENTO-VEHICLES-v0.2.1.html', len(s), 'chars')
