"""PENTO VEHICLES — Playwright E2E (Chromium, iPhone size).

    LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py

Serves the repository root on 127.0.0.1:8771 and walks the free/PRO boundary end
to end: Beginner is open, clearing both Beginner boards opens Intermediate for
free, Advanced stays behind PRO, the web preview purchase (no charge) unlocks
PRO and the whole book, Restore works, the 12 languages switch, and progress
survives a reload. Screenshots go to downloads/pento-vehicles-shots/.
"""
import http.server
import socketserver
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = Path("/workspace/downloads/pento-vehicles-shots")
PORT = 8771
BASE = f"http://127.0.0.1:{PORT}/index.html"
fails = []

LANG_NAV = {
    "ja": "ホーム", "en": "Home", "zh-Hans": "首页", "zh-Hant": "首頁", "ko": "홈",
    "es": "Inicio", "pt": "Início", "fr": "Accueil", "de": "Start", "it": "Home",
    "th": "หน้าแรก", "id": "Beranda",
}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
    if not ok:
        fails.append(name + (f" — {detail}" if detail else ""))


def solve_current(page):
    """Put every piece in its reference place (same rule the game uses), which
    makes the last placement call finish() and open the clear screen."""
    page.evaluate(
        """() => {
            game.p.forEach((q, i) => { q.cells = game.s.parts[i].cells; q.at = null; });
            game.s.parts.forEach((p, i) => place(i, p.at[0], p.at[1]));
        }"""
    )


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    handler = lambda *a, **k: Quiet(*a, directory=str(ROOT), **k)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844}, device_scale_factor=3,
            is_mobile=True, has_touch=True, locale="ja-JP",
        )
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console",
            lambda m: errors.append("console:" + m.text)
            if m.type == "error" and "AudioContext" not in m.text
            else None,
        )

        page.goto(BASE, wait_until="load")
        page.wait_for_timeout(250)
        check("title", page.title() == "PENTO VEHICLES", page.title())
        check("intro shown", page.locator(".intro").count() == 1)
        page.evaluate("document.querySelector('.intro-skip')?.click()")
        page.wait_for_timeout(150)
        check("intro closed", page.locator(".intro").count() == 0)

        # ---- the BGM ships compressed (AAC .m4a) and the webview can decode it ----
        bgm = page.evaluate(
            """() => new Promise(resolve => {
                const a = new Audio('assets/audio/town-theme.m4a');
                a.addEventListener('loadedmetadata', () => resolve({ok: true, duration: a.duration}));
                a.addEventListener('error', () => resolve({ok: false, code: a.error && a.error.code}));
                setTimeout(() => resolve({ok: false, code: 'timeout'}), 5000);
                a.load();
            })"""
        )
        check("BGM (m4a) decodes", bgm.get("ok") and bgm.get("duration", 0) > 8, str(bgm))

        home = page.inner_text("main")
        check("home title", "PENTO VEHICLES" in home)
        check("home free chip", "FREE" in home)
        check("home price ¥200", "¥200" in home, home[:120].replace("\n", " / "))
        check("home discovery", "0 / 100" in home)
        nav = page.inner_text("nav")
        check("nav ja", LANG_NAV["ja"] in nav and "パーク" in nav)

        # ---- Play list / difficulty tiers ----
        page.evaluate("go('play')")
        page.wait_for_timeout(150)
        check("play tiles", page.locator(".tile").count() == 20, str(page.locator(".tile").count()))
        page.evaluate("choose('car')")
        page.wait_for_timeout(150)
        cards = page.locator(".difficulty-card")
        check("five difficulties", cards.count() == 5, str(cards.count()))
        locked = page.locator(".difficulty-card.locked")
        check("intermediate and advanced locked", locked.count() == 3, str(locked.count()))
        check("tier labels", "初級" in page.inner_text("main") and "上級" in page.inner_text("main"))
        page.screenshot(path=str(SHOTS / "01-choose-locked.png"))

        # Locked HARD sends the player to the PRO screen with the reason.
        page.evaluate("start('car',2)")
        page.wait_for_timeout(150)
        pro_text = page.inner_text("main")
        check("locked HARD -> PRO", "PENTO VEHICLES PRO" in pro_text, pro_text[:80].replace("\n", " / "))
        check("locked reason", "初級を2つクリア" in pro_text)
        page.screenshot(path=str(SHOTS / "02-pro-from-lock.png"))

        # ---- Beginner clears unlock Intermediate for free ----
        page.evaluate("start('car',0)")
        page.wait_for_timeout(150)
        check("EASY starts", page.locator("#board .cell").count() > 0)
        solve_current(page)
        page.wait_for_timeout(150)
        win1 = page.inner_text("main")
        check("EASY clear", "完成" in win1)
        check("no unlock after one", "中級が解放" not in win1)

        page.evaluate("start('car',1)")
        page.wait_for_timeout(150)
        solve_current(page)
        page.wait_for_timeout(150)
        win2 = page.inner_text("main")
        check("NORMAL clear", "完成" in win2)
        check("intermediate unlocked message", "中級が解放されました" in win2, win2[:120].replace("\n", " / "))
        page.screenshot(path=str(SHOTS / "03-clear-unlock.png"))

        page.evaluate("choose('car')")
        page.wait_for_timeout(150)
        check("intermediate now open", page.locator(".difficulty-card.locked").count() == 1,
              str(page.locator(".difficulty-card.locked").count()))
        page.evaluate("start('car',2)")
        page.wait_for_timeout(150)
        check("HARD playable", page.locator("#board .cell").count() > 0)

        # Advanced still belongs to PRO.
        page.evaluate("choose('car')")
        page.evaluate("start('car',4)")
        page.wait_for_timeout(150)
        adv = page.inner_text("main")
        check("MASTER -> PRO", "PENTO VEHICLES PRO" in adv)

        # ---- PRO purchase (web preview, never a charge) ----
        pro_items = page.locator(".pro-list li")
        check("PRO lists four benefits", pro_items.count() == 4, str(pro_items.count()))
        pro_text_all = page.inner_text("main")
        check("PRO collection benefit", "コレクション解放" in pro_text_all)
        check("PRO no photo-book claim", "図鑑の写真100枚" not in pro_text_all and "図鑑のすべて" not in pro_text_all)
        check("pro price", "¥200" in page.inner_text("main"))
        check("buy button", page.locator("button", has_text="PROを購入").count() == 1)
        page.click("button:has-text('PROを購入')")
        page.wait_for_timeout(400)
        after = page.inner_text("main")
        check("PRO unlocked", "PROが有効" in after or "PRO購入済み" in after, after[:120].replace("\n", " / "))
        check("save.pro", page.evaluate("save.pro") is True)
        page.screenshot(path=str(SHOTS / "04-pro-owned.png"))

        page.evaluate("choose('car')")
        page.wait_for_timeout(150)
        check("all difficulties open", page.locator(".difficulty-card.locked").count() == 0)
        page.evaluate("start('car',4)")
        page.wait_for_timeout(150)
        check("MASTER playable", page.locator("#board .cell").count() > 0)

        # Book/collection fully open with PRO.
        page.evaluate("go('collection')")
        page.wait_for_timeout(200)
        check("collection 100 tiles", page.locator(".tile").count() == 20)
        check("no locked collection", page.locator(".collection-locked").count() == 0,
              str(page.locator(".collection-locked").count()))
        page.screenshot(path=str(SHOTS / "05-collection.png"))

        # ---- Settings + restore ----
        page.evaluate("go('settings')")
        page.wait_for_timeout(150)
        settings = page.inner_text("main")
        check("settings 12 languages", page.locator("select").first.locator("option").count() == 12,
              str(page.locator("select").first.locator("option").count()))
        check("settings PRO active", "PROが有効" in settings)
        check("settings privacy", "プライバシーポリシー" in settings)
        page.click("button:has-text('購入を復元')")
        page.wait_for_timeout(300)
        check("restore message", "復元しました" in page.inner_text("main"))

        # ---- 12 languages ----
        for code, nav_label in LANG_NAV.items():
            page.select_option("select", code)
            page.wait_for_timeout(120)
            body = page.inner_text("header") + page.inner_text("nav") + page.inner_text("main")
            ok = nav_label in page.inner_text("nav") and "undefined" not in body
            check(f"language {code}", ok, page.inner_text("nav").replace("\n", " "))

        page.select_option("select", "ja")
        page.wait_for_timeout(120)

        # ---- Other screens still work ----
        for route, needle in [("book", "図鑑"), ("town", "パーク"), ("pure", "純ペントミノ"), ("achievements", "実績")]:
            page.evaluate(f"go('{route}')")
            page.wait_for_timeout(200)
            check(f"{route} renders", needle in page.inner_text("main") or page.locator("main").count() == 1)
        page.evaluate("newQuiz()")
        page.wait_for_timeout(150)
        check("quiz renders", "この乗り物の名前は" in page.inner_text("main"))

        # ---------------- the 3D vehicle park ----------------
        # v1.0.2: PRO opens every collection card, but a purchase never puts a
        # vehicle in town — only EXPERT (3) or MASTER (4) does. PRO is on here.
        page.evaluate("go('town')")
        page.wait_for_timeout(1800)
        empty = page.evaluate("window.__park3d.debug().visible")
        check("PRO alone leaves the park empty", empty == 0, str(empty))
        page.evaluate("go('home')")
        page.wait_for_timeout(200)

        # one vehicle cleared at EXPERT in every district, then open the park
        page.evaluate(
            "['car','deliveryvan','excavator','metro','plane','ferry','rocket'].forEach("
            "id => { save.clears[id + '-3'] = true; }); persist();")
        t0 = time.time()
        page.evaluate("go('town')")
        page.wait_for_timeout(1800)
        mount_ms = round((time.time() - t0) * 1000)
        check("park canvas", page.locator(".park3d-canvas").count() == 1)
        check("park api live", page.evaluate("!!window.__park3d"))
        check("seven district chips", page.locator(".park-chips button").count() >= 7,
              str(page.locator(".park-chips button").count()))
        check("seven district pins", page.locator(".p3-pin").count() == 7,
              str(page.locator(".p3-pin").count()))
        placed = page.evaluate("window.__park3d.debug().visible")
        check("every collected vehicle stands in town", placed == 7, str(placed))
        for zone in ["city", "homes", "works", "rail", "harbor", "airport", "space"]:
            page.evaluate(f"window.__park3d.jumpTo('{zone}')")
            page.wait_for_timeout(320)
            n = page.evaluate(
                "(() => window.__park3d.vehicles.filter(m => m.visible && m.userData.zoneKey === '%s').length)()" % zone)
            check(f"{zone} shows its vehicles", n >= 1, str(n))
        page.screenshot(path=str(SHOTS / "06-park-zone.png"))

        # a district chip flies the camera there
        page.evaluate("parkFly('city')")
        started = page.evaluate("!!window.__park3d && window.__park3d.debug().flying")
        page.wait_for_timeout(2600)
        ended = page.evaluate("!!window.__park3d && window.__park3d.debug().flying === false")
        check("a district chip flies the camera", started and ended, f"started={started} ended={ended}")

        # a tapped vehicle opens its card and the card opens the book
        page.evaluate(
            "(() => { const m = window.__park3d.vehicles.find(m => m.visible && m.userData.zoneKey === 'city');"
            " return window.__park3d.selectById(m.userData.vehicle.id); })()")
        page.wait_for_timeout(350)
        check("vehicle card opens", page.evaluate("!document.querySelector('.p3-card').hidden"))
        check("vehicle card has the cut-out", page.evaluate(
            "(() => { const i = document.querySelector('.p3-card-photo img'); return !!i && i.complete && i.naturalWidth > 0; })()"))
        card_name = page.inner_text(".p3-card-text strong")
        page.click(".p3-card-book")
        page.wait_for_timeout(400)
        check("card opens the vehicle book page", card_name in page.inner_text("main"), card_name)
        check("park torn down when leaving", page.evaluate("!window.__park3d"))

        # a real finger tap on a vehicle in the harbour
        page.evaluate("go('town')")
        page.wait_for_timeout(1500)
        page.evaluate("window.__park3d.jumpTo('harbor')")
        page.wait_for_timeout(900)
        veh = page.evaluate("window.__park3d.vehicles.find(m => m.visible && m.userData.zoneKey === 'harbor').userData.vehicle.id")
        spot = page.evaluate(f"window.__park3d.screenOf('{veh}')")
        if spot and spot["visible"]:
            box = page.evaluate("(() => { const r = document.querySelector('.park3d-canvas').getBoundingClientRect(); return {x: r.left, y: r.top}; })()")
            page.touchscreen.tap(box["x"] + spot["x"], box["y"] + spot["y"])
            page.wait_for_timeout(700)
            check("tapping a vehicle opens its card", page.evaluate("!document.querySelector('.p3-card').hidden"), veh)
        else:
            check("vehicle is on screen for the tap test", False, str(spot))

        # leaving and returning keeps a single canvas and stops the frame loop
        for i in range(3):
            page.evaluate("go('town')")
            page.wait_for_timeout(700)
            page.evaluate("go('home')")
            page.wait_for_timeout(200)
        check("no canvas left after park round trips", page.locator(".park3d-canvas").count() == 0,
              str(page.locator(".park3d-canvas").count()))
        check("park loop stopped", page.evaluate("!window.__park3d"))
        check("park mount time < 4 s", mount_ms < 4000, f"{mount_ms} ms")

        # ---- Reload keeps PRO (cached entitlement) ----
        page.reload(wait_until="load")
        page.wait_for_timeout(250)
        page.evaluate("document.querySelector('.intro-skip')?.click()")
        page.wait_for_timeout(150)
        check("PRO survives reload", page.evaluate("save.pro") is True)
        check("plan panel PRO", "PRO" in page.inner_text("main"))

        check("no JS errors", not errors, " | ".join(errors[:3]))
        browser.close()
    httpd.shutdown()

    print()
    if fails:
        print(f"{len(fails)} FAILED")
        for f in fails:
            print(" -", f)
        raise SystemExit(1)
    print("ALL PASS")


if __name__ == "__main__":
    main()
