// Builds www/ from the repository root (GitHub Pages keeps serving the root).
// The iOS project syncs from www/, so the same files the browser runs are the
// files the app bundle carries. assets/icon/ holds the icon masters and the
// splash (used to generate the iOS asset catalog), so it is not shipped inside
// the web bundle.
//
//   node tools/make-www.mjs        # build and print the size
//   import { makeWww } from './make-www.mjs'   # build from the e2e runner
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export function makeWww(root = process.cwd()) {
  const www = path.join(root, 'www');
  fs.rmSync(www, { recursive: true, force: true });
  fs.mkdirSync(www, { recursive: true });

  for (const file of ['index.html', 'manifest.webmanifest', 'style.css', 'data.js', 'engine.js', 'pure.js', 'locales.js', 'progression.js', 'pro.js', 'park3d.js', 'app.js', 'sw.js', 'privacy.html', 'icon-192.png', 'icon-512.png', 'icon-180.png']) {
    fs.copyFileSync(path.join(root, file), path.join(www, file));
  }
  fs.cpSync(path.join(root, 'assets', 'photos'), path.join(www, 'assets', 'photos'), { recursive: true });
  // Vehicle cut-outs for the park (transparent silhouettes) and the bundled pop font.
  fs.cpSync(path.join(root, 'assets', 'cutouts'), path.join(www, 'assets', 'cutouts'), { recursive: true });
  fs.cpSync(path.join(root, 'assets', 'fonts'), path.join(www, 'assets', 'fonts'), { recursive: true });
  // Only the shipped BGM (AAC .m4a, 71 KB) lives in assets/audio; the lossless
  // master stays in assets/audio-src/ and is never bundled.
  fs.cpSync(path.join(root, 'assets', 'audio'), path.join(www, 'assets', 'audio'), { recursive: true });
  // Three.js for the 3D vehicle park.
  fs.cpSync(path.join(root, 'assets', 'vendor'), path.join(www, 'assets', 'vendor'), { recursive: true });

  const count = (p) =>
    fs.statSync(p).isDirectory()
      ? fs.readdirSync(p).reduce((n, f) => n + count(path.join(p, f)), 0)
      : 1;
  const bytes = (p) =>
    fs.statSync(p).isDirectory()
      ? fs.readdirSync(p).reduce((n, f) => n + bytes(path.join(p, f)), 0)
      : fs.statSync(p).size;

  return { dir: www, files: count(www), kb: Math.round(bytes(www) / 1024) };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const { files, kb } = makeWww();
  console.log(`Built www/ for PENTO VEHICLES — ${files} files, ${kb} KB`);
}
