/**
 * Playwright walkthrough of the real game — PENTO VEHICLES, 15-piece ceiling and
 * the park collection rule.
 *
 *   node tools/e2e-serve.mjs 8093          # serves www/ and runs this script
 *   node tests/e2e.cjs                     # or against a server already on :8080
 *
 * What it proves:
 *   1. every one of the 500 vehicle boards cuts into 4 / 7 / 10 / 12 / 15 pieces
 *      and the hardest board never passes 15;
 *   2. the five difficulty cards gate exactly as before (Beginner free, HARD and
 *      EXPERT after both Beginner boards, MASTER with PRO);
 *   3. a board can be played to the win screen at every difficulty through the
 *      app's own placement code;
 *   4. a vehicle joins the park and the collection only when EXPERT or MASTER is
 *      cleared — EASY, NORMAL and HARD leave it locked — and the copy says so in
 *      both Japanese and English.
 *
 * Screenshots land in ../../downloads/pento-vehicles-15p-*.png.
 */
const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs');

const BASE = process.env.BASE_URL || 'http://localhost:8080';
const OUT = path.resolve(__dirname, '..', '..', '..', 'downloads');
const shot = (name) => path.join(OUT, `pento-vehicles-15p-${name}.png`);

const LEVELS = ['EASY', 'NORMAL', 'HARD', 'EXPERT', 'MASTER'];
const PIECES = [4, 7, 10, 12, 15];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, reducedMotion: 'reduce' });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
  let checks = 0;
  const assert = (ok, message) => { checks += 1; if (!ok) throw new Error('ASSERT: ' + message); };

  /* Play a board the way a player would: orient each piece until it can take its
     slot, then drop it through place(). place() runs the app's own valid/solved
     check and calls finish(), which opens the win screen. */
  await page.goto(BASE + '/', { waitUntil: 'networkidle' });
  await page.evaluate(() => localStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });
  await page.evaluate(() => {
    window.__solve = (id, l) => {
      start(id, l);
      if (typeof game === 'undefined' || !game || game.s.id !== id + '-' + l) return 'not-started:' + (typeof game !== 'undefined' && game ? game.s.id : 'none');
      const s = game.s;
      for (let i = 0; i < s.parts.length; i++) {
        const ref = s.parts[i];
        let c = game.p[i].cells;
        let found = JSON.stringify(c) === JSON.stringify(ref.cells);
        for (let f = 0; f < 2 && !found; f++) {
          c = f ? flip(c) : c;
          for (let r = 0; r < 4; r++) { if (JSON.stringify(c) === JSON.stringify(ref.cells)) { found = true; break; } c = rotate(c); }
        }
        if (!found) return 'orientation-missing-' + i;
        game.p[i].cells = ref.cells;
        if (!place(i, ref.at[0], ref.at[1])) return 'place-failed-' + i;
      }
      return 'solved';
    };
    window.__pieces = (id, l) => stage(vehicle(id), l).parts.length;
    window.__parkCount = () => VEHICLES.filter(inPark).length;
  });

  // ------------------------------------------------------------ 1. boot
  assert(await page.locator('main h1').first().innerText() === 'PENTO VEHICLES', 'home hero');
  assert((await page.locator('nav button').count()) === 5, 'five tabs');
  const worst = await page.evaluate(() => {
    let max = 0;
    const per = [[], [], [], [], []];
    for (const v of VEHICLES) {
      for (let l = 0; l < 5; l++) {
        const s = stage(v, l);
        per[l].push(s.parts.length);
        max = Math.max(max, s.parts.length);
        const avg = s.mask.size / s.parts.length;
        for (const p of s.parts) {
          if (p.cells.length < 3 || p.cells.length / avg > 2.02) return { bad: v.id + '-' + l };
          const set = new Set(p.cells.map(([x, y]) => x + ',' + y));
          if (!connected(set)) return { bad: 'piece ' + v.id + '-' + l };
        }
        if (!connected(new Set(s.mask.keys()))) return { bad: 'mask ' + v.id + '-' + l };
        if (!solved(s, s.parts.map((p) => ({ cells: p.cells, at: p.at })))) return { bad: 'solve ' + v.id + '-' + l };
      }
    }
    return { per: per.map((a) => [Math.min(...a), Math.max(...a)]), max };
  });
  assert(!worst.bad, 'every board cuts and solves: ' + worst.bad);
  assert(worst.max === 15, 'hardest board is exactly 15 pieces, got ' + worst.max);
  assert(JSON.stringify(worst.per) === JSON.stringify(PIECES.map((n) => [n, n])), 'piece counts ' + JSON.stringify(worst.per));
  console.log('piece counts per level', JSON.stringify(worst.per));
  await page.screenshot({ path: shot('01-home') });

  // ------------------------------------------------- 2. difficulty gating
  await page.evaluate(() => choose('car'));
  await page.waitForTimeout(200);
  assert((await page.locator('.difficulty-card').count()) === 5, 'five difficulty cards');
  assert((await page.locator('.difficulty-card.locked').count()) === 3, 'only the beginner boards are open at first');
  const labels = await page.locator('.difficulty-card').allInnerTexts();
  assert(labels[0].includes('EASY') && labels[4].includes('MASTER'), 'level names ' + labels.join(' / '));
  assert(!labels[2].includes('パーク解放'), 'a locked card carries no park label');
  await page.screenshot({ path: shot('02-difficulty-locked') });

  // -------------------------------------- 3. EASY and NORMAL through the UI
  await page.locator('.difficulty-card').nth(0).click();
  await page.waitForTimeout(300);
  assert((await page.locator('.tray .piece').count()) === 4, 'EASY shows 4 pieces');
  assert((await page.locator('.board-toolbar strong').innerText()).includes('4/4'), 'EASY toolbar count');
  await page.screenshot({ path: shot('03-easy-board') });
  assert(await page.evaluate(() => __solve('car', 0)) === 'solved', 'EASY solved');
  assert((await page.locator('.hero h1').innerText()).includes('完成'), 'EASY win screen');
  assert(!(await page.locator('.reward').count()), 'EASY wins nothing yet');
  await page.screenshot({ path: shot('04-easy-win') });

  assert(await page.evaluate(() => __solve('car', 1)) === 'solved', 'NORMAL solved');
  assert((await page.locator('main').innerText()).includes('中級が解放'), 'NORMAL opens Intermediate');
  await page.evaluate(() => choose('car'));
  await page.waitForTimeout(200);
  assert((await page.locator('.difficulty-card.locked').count()) === 1, 'HARD and EXPERT open after both Beginner boards');
  const openLabels = await page.locator('.difficulty-card').allInnerTexts();
  assert(openLabels[3].includes('パーク解放'), 'EXPERT carries the park label: ' + openLabels.join(' / '));
  assert(!openLabels[0].includes('パーク解放') && !openLabels[1].includes('パーク解放') && !openLabels[2].includes('パーク解放'), 'the easier cards carry no park label');
  assert(openLabels[4].includes('PRO'), 'MASTER still waits for PRO');
  await page.screenshot({ path: shot('05-difficulty-open') });

  // ------------------------------- 4. the park and collection stay closed
  assert((await page.evaluate(() => __parkCount())) === 0, 'park empty after Beginner clears');
  await page.evaluate(() => go('town'));
  await page.waitForTimeout(600);
  assert((await page.locator('.park-title').innerText()).includes('0/100'), 'park counter 0/100');
  assert((await page.locator('.park-empty-card').innerText()).includes('EXPERT'), 'park empty card names the rule');
  await page.screenshot({ path: shot('06-park-empty') });

  await page.evaluate(() => go('collection'));
  await page.waitForTimeout(200);
  const lockedCopy = await page.locator('.collection-locked').first().innerText();
  assert(lockedCopy.includes('EXPERT') && lockedCopy.includes('MASTER'), 'collection locked copy: ' + lockedCopy);
  assert((await page.locator('.collection-note').innerText()).includes('EXPERT'), 'collection note names the rule');
  await page.screenshot({ path: shot('07-collection-locked') });

  // ------------------------------------------- 5. HARD still does not count
  assert(await page.evaluate(() => __pieces('car', 2)) === 10, 'HARD has 10 pieces');
  assert(await page.evaluate(() => __solve('car', 2)) === 'solved', 'HARD solved');
  assert(!(await page.locator('.reward').count()), 'HARD wins no collection card');
  assert((await page.locator('main').innerText()).includes('EXPERT'), 'HARD win screen points at EXPERT or MASTER');
  await page.screenshot({ path: shot('08-hard-win') });
  assert((await page.evaluate(() => __parkCount())) === 0, 'park still empty after HARD');

  // ---------------------------------- 6. EXPERT collects the vehicle
  assert(await page.evaluate(() => __pieces('car', 3)) === 12, 'EXPERT has 12 pieces');
  assert(await page.evaluate(() => __solve('car', 3)) === 'solved', 'EXPERT solved');
  const winText = await page.locator('main').innerText();
  assert(winText.includes('写真ゲット') && winText.includes('パーク'), 'EXPERT wins the photo and the park: ' + winText.slice(0, 120));
  await page.screenshot({ path: shot('09-expert-win') });
  assert((await page.evaluate(() => __parkCount())) === 1, 'EXPERT puts one vehicle in the park');
  await page.evaluate(() => go('town'));
  await page.waitForTimeout(800);
  assert((await page.locator('.park-title').innerText()).includes('1/100'), 'park counter 1/100');
  const parkText = await page.locator('.park').innerText();
  assert(parkText.includes('EXPERT') && parkText.includes('MASTER'), 'park hint names the rule: ' + parkText.slice(0, 160));
  await page.screenshot({ path: shot('10-park-one') });
  await page.evaluate(() => go('collection'));
  await page.waitForTimeout(200);
  assert((await page.locator('.collection-note').innerText()).includes('1 / 100'), 'collection counts the card');
  await page.screenshot({ path: shot('11-collection-one') });

  // --------------------------------- 7. MASTER needs PRO and has 15 pieces
  await page.evaluate(() => choose('bus'));
  await page.waitForTimeout(200);
  const busLabels = await page.locator('.difficulty-card').allInnerTexts();
  assert(busLabels[4].includes('PRO'), 'MASTER is PRO only on a fresh vehicle');
  await page.evaluate(() => start('bus', 4));
  await page.waitForTimeout(200);
  assert((await page.locator('main').innerText()).includes('PRO'), 'a locked MASTER board opens the PRO screen');
  assert(await page.evaluate(async () => { await buyPro(); return save.pro === true; }) === true, 'preview PRO unlocks');
  await page.waitForTimeout(200);
  assert((await page.evaluate(() => __parkCount())) === 1, 'PRO fills the collection cards but never the park');
  await page.evaluate(() => choose('bus'));
  await page.waitForTimeout(200);
  const proLabels = await page.locator('.difficulty-card').allInnerTexts();
  assert(proLabels[4].includes('パーク解放') && !proLabels[4].includes('PROのみ'), 'MASTER carries the park label once PRO is on: ' + proLabels[4]);
  await page.screenshot({ path: shot('12a-master-open') });
  assert(await page.evaluate(() => __pieces('bus', 4)) === 15, 'MASTER has 15 pieces');
  assert(await page.evaluate(() => __solve('bus', 4)) === 'solved', 'MASTER solved');
  assert((await page.locator('main').innerText()).includes('パーク'), 'MASTER win screen shows the park reward: ' + (await page.locator('main').innerText()).slice(0, 140));
  assert((await page.evaluate(() => __parkCount())) === 2, 'MASTER collects its own vehicle too');
  await page.waitForTimeout(200);
  await page.evaluate(() => start('bus', 4));
  await page.waitForTimeout(300);
  assert((await page.locator('.tray .piece').count()) === 15, 'MASTER tray shows 15 pieces');
  assert((await page.locator('.board-toolbar strong').innerText()).includes('15/15'), 'MASTER toolbar count');
  await page.screenshot({ path: shot('12-master-15-pieces') });
  assert(await page.evaluate(() => __solve('bus', 4)) === 'solved', 'MASTER solved again for the tray');

  // -------------------------------- 8. the pure pentomino boards still work
  await page.evaluate(() => go('pure'));
  await page.waitForTimeout(200);
  assert(await page.evaluate(() => PURE_VEHICLES.every((v) => makePureStage(v).parts.length === 12)), 'pure boards keep 12 pieces');
  assert(await page.evaluate(() => __solve(PURE_VEHICLES[0].id, 0)) === 'solved', 'pure board solved');

  // ------------------------------- 9. progress survives a reload, English copy
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForTimeout(400);
  assert(await page.evaluate(() => save.clears['car-3'] === true && save.clears['bus-4'] === true), 'clears persisted');
  assert((await page.evaluate(() => VEHICLES.filter(inPark).length)) === 2, 'park kept after reload');
  await page.evaluate(() => { save.lang = 'en'; persist(); render(); });
  await page.waitForTimeout(200);
  await page.evaluate(() => go('collection'));
  await page.waitForTimeout(200);
  const enNote = await page.locator('.collection-note').innerText();
  assert(enNote.includes('EXPERT') && enNote.includes('MASTER'), 'English collection note: ' + enNote);
  await page.screenshot({ path: shot('13-collection-en') });
  await page.evaluate(() => go('town'));
  await page.waitForTimeout(800);
  const enPark = await page.locator('.park').innerText();
  assert(enPark.includes('EXPERT') && enPark.includes('MASTER'), 'English park copy: ' + enPark.slice(0, 160));
  await page.screenshot({ path: shot('14-park-en') });
  await page.evaluate(() => { save.lang = 'ja'; persist(); render(); });

  // ------------------------------------------------------- 10. no errors
  assert(errors.length === 0, 'console clean: ' + JSON.stringify(errors.slice(0, 5)));
  console.log(`E2E PASS — ${checks} checks`);
  await browser.close();
})().catch(async (error) => {
  console.error(error.message);
  process.exit(1);
});
