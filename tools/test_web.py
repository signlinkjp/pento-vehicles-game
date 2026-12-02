"""PENTO VEHICLES — iPhone サイズの Web スモークテスト（Chromium）。

    LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py

リポジトリ直下を http://127.0.0.1:8771/ で配信し、ホーム→遊ぶ→難易度→盤面→図鑑→
のりものタウン→クイズ→設定 を順に開いて、表示・画像・保存・JSエラーを確認する。
スクリーンショットは downloads/pento-vehicles-shots/ に保存。
"""
import http.server
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = Path("/workspace/downloads/pento-vehicles-shots")
PORT = 8771
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
    if not ok:
        fails.append(name + (f" — {detail}" if detail else ""))


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(ROOT), **k)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=3,
            is_mobile=True,
            has_touch=True,
            locale="ja-JP",
        )
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console",
            lambda m: errors.append("console:" + m.text)
            # ヘッドレス環境には音声デバイスが無く、WebAudio が必ず失敗する。アプリ側のエラーではないので除外する。
            if m.type == "error" and "AudioContext" not in m.text
            else None,
        )

        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load")
        check("title", page.title() == "PENTO VEHICLES", page.title())
        page.wait_for_timeout(300)
        page.evaluate("document.querySelector('.intro button')?.click()")
        page.wait_for_timeout(200)
        page.screenshot(path=str(SHOTS / "01-home.png"))

        check("hero title", "PENTO VEHICLES" in page.inner_text(".hero"))
        check("photos in home", page.eval_on_selector(".hero .vehicle-photo", "i => i.complete && i.naturalWidth > 0"))
        check("nav 5 buttons", page.eval_on_selector_all(".nav button", "b => b.length") == 5)

        # 遊ぶ: 100 vehicles
        page.click(".nav button:nth-child(2)")
        page.wait_for_timeout(300)
        n = page.eval_on_selector_all(".tile", "t => t.length")
        check("play grid page 1 of 5 (20 tiles)", n == 20 and "1 / 5" in page.inner_text(".pagination"), f"{n} tiles")
        check("all tile images loaded", page.eval_on_selector_all(".tile img", "a => a.every(i => i.complete && i.naturalWidth > 0)"))

        page.screenshot(path=str(SHOTS / "02-play.png"))

        # フィルタ: 鉄道
        page.evaluate("setFilter('鉄道')")
        page.wait_for_timeout(150)
        n2 = page.eval_on_selector_all(".tile", "t => t.length")
        check("filter rail = 15", n2 == 15, str(n2))
        page.evaluate("setFilter('all')")

        # バスを選び EASY を開始
        page.evaluate("start('bus',0)")
        page.wait_for_timeout(300)
        cells = page.eval_on_selector_all("#board .cell", "c => c.length")
        pieces = page.eval_on_selector_all("#tray .piece", "t => t.length")
        check("board rendered", cells > 20 and pieces > 2, f"{cells} cells / {pieces} pieces")
        check("board fits viewport", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        page.screenshot(path=str(SHOTS / "03-board.png"))

        # ピースを置く（1つ目を選び、空きセルへタップ）
        placed = page.evaluate(
            """() => {
              const st = game.s, p = game.p;
              const cell = document.querySelector('#board .cell:not(.placed)');
              const x = +cell.dataset.x, y = +cell.dataset.y;
              const before = game.p.filter(q => q.at).length;
              tapPlace(x, y);
              return game.p.filter(q => q.at).length - before;
            }"""
        )
        check("tap places a piece", placed == 1, str(placed))

        # Undo
        page.evaluate("undo()")
        page.wait_for_timeout(100)
        check("undo works", page.evaluate("game.p.filter(q => q.at).length") == 0)

        # 図鑑 → 詳細
        page.evaluate("go('book')")
        page.wait_for_timeout(150)
        check("book lists all 100 in 5 pages", page.eval_on_selector_all(".tile", "t => t.length") == 20 and "1 / 5" in page.inner_text(".pagination"))
        check("book page shows photo art for every tile", page.eval_on_selector_all(".tile .vehicle-photo", "a => a.length") == 20)
        page.evaluate("detail('rocket')")
        page.wait_for_timeout(200)
        check("detail text", "ロケット" in page.inner_text("main"))
        page.screenshot(path=str(SHOTS / "04-detail.png"))

        # クイズ
        page.evaluate("newQuiz()")
        page.wait_for_timeout(200)
        check("quiz options 4", page.eval_on_selector_all("main .grid button", "b => b.length") == 4)
        page.screenshot(path=str(SHOTS / "05-quiz.png"))

        # 純ペントミノ15面
        page.evaluate("go('pure')")
        page.wait_for_timeout(200)
        check("pure page 15 boards", page.eval_on_selector_all(".tile", "t => t.length") == 15)
        page.evaluate("start('pentomino-01',0)")
        page.wait_for_timeout(400)
        pcells = page.eval_on_selector_all("#board .cell", "c => c.length")
        ppieces = page.eval_on_selector_all("#tray .piece", "t => t.length")
        check("pure board 60 cells / 12 pieces", pcells == 60 and ppieces == 12, f"{pcells} / {ppieces}")
        check("pure board fits viewport", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        page.screenshot(path=str(SHOTS / "03b-pure-board.png"))

        # ---- のりものパーク v0.3.4（全画面・切り抜き・ドラッグ／ズーム）
        page.evaluate("save.clears['car-0']=true; save.clears['bus-0']=true; save.clears['train-0']=true; persist(); go('town')")
        page.wait_for_timeout(700)
        check("park is full screen", page.evaluate(
            "() => { const r = document.querySelector('.park').getBoundingClientRect();"
            " return Math.abs(r.width - innerWidth) < 2 && Math.abs(r.height - innerHeight) < 2; }"))
        check("park hides header and nav", page.evaluate(
            "() => getComputedStyle(document.querySelector('header')).display === 'none'"
            " && getComputedStyle(document.querySelector('.nav')).display === 'none'"))
        check("park world is wider than 2 screens", page.evaluate(
            "() => document.querySelector('#parkWorld').getBoundingClientRect().width > innerWidth * 2"))
        check("park cut-outs render", page.eval_on_selector_all(
            ".park-veh img", "a => a.length >= 3 && a.every(i => i.complete && i.naturalWidth > 0)"))
        check("park cut-outs have transparency", page.evaluate("""async () => {
            const img = new Image(); img.src = 'assets/cutouts/car.webp';
            await new Promise(r => { img.onload = r; img.onerror = r; });
            const c = document.createElement('canvas');
            c.width = img.naturalWidth; c.height = img.naturalHeight;
            const x = c.getContext('2d'); x.drawImage(img, 0, 0);
            const d = x.getImageData(0, 0, 4, 4).data;
            let a = 0;
            for (let i = 3; i < d.length; i += 4) a = Math.max(a, d[i]);
            return a < 40;
        }"""))
        check("park uses the bundled rounded font", page.evaluate("document.fonts.check('16px MPlusRound')"))
        page.screenshot(path=str(SHOTS / "06-park.png"))
        before = page.evaluate("document.querySelector('#parkWorld').style.transform")
        page.mouse.move(195, 420)
        page.mouse.down()
        page.mouse.move(55, 420, steps=8)
        page.mouse.up()
        page.wait_for_timeout(500)
        after = page.evaluate("document.querySelector('#parkWorld').style.transform")
        check("drag pans the park", before != after, f"{before[:26]} -> {after[:26]}")
        page.evaluate("parkZoom(1)")
        page.wait_for_timeout(500)
        check("zoom-in works", page.evaluate("PK.s > 1.2"), str(page.evaluate("PK.s")))
        page.evaluate("parkPin({stopPropagation(){}}, 87)")
        page.wait_for_timeout(600)
        check("area jump centres the harbour", page.evaluate(
            "() => Math.abs(((PK.vw/2 - PK.x) / (PK.s * PK.ww)) * 100 - 87) < 4"))
        check("minimap shows the viewport window", page.evaluate(
            "() => parseFloat(document.querySelector('#parkMiniWin').style.width) > 0"))
        check("park has no page scroll", page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
        page.screenshot(path=str(SHOTS / "06b-park-harbor.png"))
        page.evaluate("PK.moved = false; parkTap({stopPropagation(){}}, 'car')")
        page.wait_for_timeout(300)
        check("tapping a vehicle shows its job", "乗用車" in page.inner_text("#parkStatus"), page.inner_text("#parkStatus"))
        page.screenshot(path=str(SHOTS / "06c-park-tap.png"))
        page.evaluate("go('home')")
        page.wait_for_timeout(200)

        # 設定
        page.evaluate("go('settings')")
        page.wait_for_timeout(150)
        check("version v0.3.4", "v0.3.4" in page.inner_text("main"))
        page.select_option("main select >> nth=0", "en")
        page.wait_for_timeout(200)
        check("english switch", "Settings" in page.inner_text("main") and "Language" in page.inner_text("main"))
        page.screenshot(path=str(SHOTS / "07-settings-en.png"))
        page.evaluate("option('lang','ja')")

        # 文字サイズ特大
        page.evaluate("option('size','xlarge')")
        page.evaluate("go('play')")
        page.wait_for_timeout(200)
        check("xlarge no horizontal scroll", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        page.screenshot(path=str(SHOTS / "08-xlarge.png"))
        page.evaluate("option('size','normal')")

        # 保存
        page.evaluate("save.clears['car-0']=true; persist()")
        page.reload(wait_until="load")
        page.wait_for_timeout(300)
        check("localStorage persists", page.evaluate("save.clears['car-0'] === true"))

        check("no JS errors", not errors, "; ".join(errors[:3]))
        browser.close()

    httpd.shutdown()
    print()
    if fails:
        print("FAILED:", len(fails))
        for f in fails:
            print(" -", f)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
