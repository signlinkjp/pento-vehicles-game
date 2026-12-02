// Builds www/ from the repository root (GitHub Pages keeps serving the root).
// The iOS project syncs from www/, so the same files the browser runs are the
// files the app bundle carries.
import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const www = path.join(root, 'www');
fs.rmSync(www, { recursive: true, force: true });
fs.mkdirSync(www, { recursive: true });

for (const file of ['index.html', 'manifest.webmanifest', 'style.css', 'data.js', 'engine.js', 'app.js', 'sw.js', 'icon-192.png', 'icon-512.png', 'icon-180.png', 'icon-1024.png']) {
  fs.copyFileSync(path.join(root, file), path.join(www, file));
}
for (const dir of ['assets']) {
  fs.cpSync(path.join(root, dir), path.join(www, dir), { recursive: true });
}

const count = (p) =>
  fs.statSync(p).isDirectory()
    ? fs.readdirSync(p).reduce((n, f) => n + count(path.join(p, f)), 0)
    : 1;

console.log(`Built www/ for PENTO VEHICLES — ${count(www)} files`);
