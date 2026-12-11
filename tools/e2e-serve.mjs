/**
 * Serve www/ and run the Playwright walkthrough in one process.
 *
 *   node tools/e2e-serve.mjs [port]      # needs playwright + chromium
 *
 * `node tests/e2e.cjs` on its own expects a server on :8080. This variant keeps
 * the server inside the same process, so a sandbox can run the whole walkthrough
 * with a single command. Screenshots land in ../../downloads.
 */
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, resolve, sep } from 'node:path';
import { spawn } from 'node:child_process';
import { makeWww } from './make-www.mjs';

const { dir: ROOT } = await makeWww();
const PORT = Number(process.argv[2] || 8093);
const SCRIPT = process.argv[3] || new URL('../tests/e2e.cjs', import.meta.url).pathname;
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.mjs': 'text/javascript; charset=utf-8',
  '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.webp': 'image/webp',
  '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.m4a': 'audio/mp4',
};
const server = createServer(async (req, res) => {
  try {
    const url = decodeURIComponent((req.url || '/').split('?')[0]);
    const path = resolve(ROOT, '.' + (url === '/' ? '/index.html' : url));
    if (!path.startsWith(ROOT + sep)) { res.writeHead(403); res.end('forbidden'); return; }
    const body = await readFile(path);
    res.writeHead(200, { 'Content-Type': MIME[extname(path)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(body);
  } catch {
    res.writeHead(404); res.end('not found');
  }
});
await new Promise((ok) => server.listen(PORT, ok));
console.log(`serving ${ROOT} on http://localhost:${PORT}`);

const child = spawn(process.execPath, [SCRIPT], {
  stdio: 'inherit',
  env: { ...process.env, BASE_URL: `http://localhost:${PORT}`, WWW_DIR: ROOT },
});
const code = await new Promise((ok) => child.on('exit', ok));
server.close();
process.exit(code ?? 1);
