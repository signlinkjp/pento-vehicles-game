"""PENTO VEHICLES — App Store screenshots (iPhone 6.7" and iPad 13", ja / en).

    LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/make-shots.py

Writes PNGs at exactly the sizes App Store Connect expects:
  1290 x 2796  (iPhone 6.7", 430x932 @3)
  2064 x 2752  (iPad 13", 1032x1376 @2)
into downloads/pento-vehicles-shots/store/{iphone,ipad}/{ja,en}/.
"""
import http.server
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path("/workspace/downloads/pento-vehicles-shots/store")
PORT = 8775
fails = []

DEVICES = {
    "iphone": {"width": 430, "height": 932, "scale": 3},
    "ipad": {"width": 1032, "height": 1376, "scale": 2},
}
LANGS = {"ja": "ja-JP", "en": "en-US"}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def seed(page, lang):
    page.evaluate(
        """(lang) => {
            save.lang = lang;
            save.sound = false; save.bgm = false; save.vibration = false; save.reduceMotion = true;
            save.clears = {}; save.boards = {}; save.pro = false; save.last = null;
            VEHICLES.slice(0, 18).forEach((v, i) => {
                save.clears[v.id + '-0'] = true;
                save.clears[v.id + '-1'] = true;
                if (i < 7) save.clears[v.id + '-2'] = true;
            });
            save.last = { id: 'fire', l: 2 };
            persist(); render();
        }""",
        lang,
    )


def part_place(page):
    page.evaluate(
        """() => {
            game.p.forEach((q, i) => { q.cells = game.s.parts[i].cells; q.at = null; });
            const n = Math.max(2, Math.round(game.s.parts.length * 0.6));
            game.s.parts.slice(0, n).forEach((p, i) => place(i, p.at[0], p.at[1]));
        }"""
    )


def full_solve(page):
    page.evaluate(
        """() => {
            game.p.forEach((q, i) => { q.cells = game.s.parts[i].cells; q.at = null; });
            game.s.parts.forEach((p, i) => place(i, p.at[0], p.at[1]));
        }"""
    )


def main():
    handler = lambda *a, **k: Quiet(*a, directory=str(ROOT), **k)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for device, spec in DEVICES.items():
            for lang, locale in LANGS.items():
                folder = OUT / device / lang
                folder.mkdir(parents=True, exist_ok=True)
                ctx = browser.new_context(
                    viewport={"width": spec["width"], "height": spec["height"]},
                    device_scale_factor=spec["scale"], is_mobile=True, has_touch=True,
                    locale=locale, reduced_motion="reduce",
                )
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load")
                page.wait_for_timeout(500)
                page.evaluate("document.querySelector('.intro-skip')?.click()")
                page.wait_for_timeout(200)
                seed(page, lang)
                page.wait_for_timeout(300)

                def shot(name):
                    page.screenshot(path=str(folder / name))
                    print(device, lang, name)

                shot("01-home.png")

                page.evaluate("choose('fire')")
                page.wait_for_timeout(250)
                shot("02-tiers.png")

                page.evaluate("start('fire',2)")
                page.wait_for_timeout(250)
                part_place(page)
                page.evaluate("expanded=true;renderGame()")
                page.wait_for_timeout(300)
                shot("03-puzzle.png")

                page.evaluate("start('fasttrain',2)")
                page.wait_for_timeout(250)
                full_solve(page)
                page.wait_for_timeout(400)
                shot("04-clear.png")

                page.evaluate("go('book')")
                page.wait_for_timeout(400)
                shot("05-book.png")

                page.evaluate("go('town')")
                page.wait_for_timeout(4300)
                shot("06-park.png")

                # The PRO screen as it appears on device: StoreKit has answered
                # "not purchased" and shows the localized price.
                page.evaluate(
                    """(lang) => {
                        PentoPro.state.mode = 'store';
                        PentoPro.state.status = 'ready';
                        PentoPro.state.owned = false;
                        PentoPro.state.priceSource = 'store';
                        PentoPro.state.price = lang === 'ja' ? '¥200' : '$1.99';
                        go('pro');
                    }""",
                    lang,
                )
                page.wait_for_timeout(350)
                shot("07-pro.png")

                if errors:
                    fails.append(f"{device}/{lang}: {errors[:3]}")
                ctx.close()
        browser.close()
    httpd.shutdown()
    if fails:
        raise SystemExit("\n".join(fails))
    print("SHOTS DONE")


if __name__ == "__main__":
    main()
