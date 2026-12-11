const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path');

const context = vm.createContext({ console, window: {} });
for (const file of ['data.js', 'engine.js', 'pure.js', 'locales.js', 'progression.js']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, file), 'utf8'), context);
}

let failures = [];
const expect = (label, ok, detail = '') => {
  if (!ok) failures.push(label + (detail ? ' — ' + detail : ''));
};

/* ---------- 1. every board still generates, splits and solves ---------- */
const boardReport = vm.runInContext(`
(() => {
  let report = [], errors = [], ids = new Set();
  const fail = (what, id) => errors.push(what + ' ' + id);
  for (const v of VEHICLES) {
    if (v.pure) throw Error('a vehicle row is marked pure: ' + v.id);
    for (let l = 0; l < 5; l++) {
      const s = makeStage(v, l);
      if (ids.has(s.id)) fail('duplicate id', s.id);
      ids.add(s.id);
      const pieces = s.parts.map(p => ({ cells: p.cells, at: p.at }));
      if (!connected(new Set(s.mask.keys()))) fail('mask', s.id);
      if (!s.parts.every(p => connected(new Set(p.cells.map(c => K(...c)))))) fail('part', s.id);
      if (!solved(s, pieces)) fail('reference placement', s.id);
      if (solved(s, startPieces(s))) fail('start state', s.id);
      const partial = pieces.map((p, i) => ({ ...p, at: i === 0 ? null : p.at }));
      if (solved(s, partial)) fail('partial solved', s.id);
      if (!valid(s, partial, 0, pieces[0].at)) fail('partial invalid', s.id);
      report.push([s.id, s.mask.size, s.parts.length]);
    }
  }
  const pureReport = [];
  for (const v of PURE_VEHICLES) {
    const s = makePureStage(v);
    if (ids.has(s.id)) fail('duplicate id', s.id);
    ids.add(s.id);
    if (s.mask.size !== 60) fail('mask size', s.id);
    if (s.parts.length !== 12) fail('piece count', s.id);
    if (!s.parts.every(p => p.cells.length === 5)) fail('piece size', s.id);
    if (new Set(s.parts.map(p => p.name)).size !== 12) fail('piece names', s.id);
    if (s.w * s.h !== 60) fail('board box', s.id);
    if (!connected(new Set(s.mask.keys()))) fail('mask', s.id);
    const pieces = s.parts.map(p => ({ cells: p.cells, at: p.at }));
    if (!solved(s, pieces)) fail('reference placement', s.id);
    if (solved(s, startPieces(s))) fail('start state', s.id);
    pureReport.push(s.id + ' ' + s.w + 'x' + s.h);
  }
  return {
    vehicles: VEHICLES.length,
    vehicleBoards: report.length,
    pureBoards: pureReport.length,
    boardCells: [Math.min(...report.map(r => r[1])), Math.max(...report.map(r => r[1]))],
    piecesPerBoard: [Math.min(...report.map(r => r[2])), Math.max(...report.map(r => r[2]))],
    pureDims: pureReport.map(r => r.split(' ')[1]),
    errors: errors.slice(0, 10),
    errorCount: errors.length
  };
})()
`, context);
console.log(JSON.stringify(boardReport));
expect('board errors', boardReport.errorCount === 0, boardReport.errors.join(', '));
expect('100 vehicles', boardReport.vehicles === 100);
expect('515 boards', boardReport.vehicleBoards + boardReport.pureBoards === 515);

/* ---------- 1b. the 15-piece ceiling and the five difficulty steps ---------- */
const design = vm.runInContext(`
(() => {
  const out = { counts: PIECE_COUNTS, max: 0, perLevel: [[],[],[],[],[]], minPiece: 999, maxRatio: 0, problems: [] };
  for (const v of VEHICLES) {
    for (let l = 0; l < 5; l++) {
      const s = makeStage(v, l), n = s.parts.length, cells = s.mask.size;
      out.max = Math.max(out.max, n);
      out.perLevel[l].push(n);
      if (n !== pieceCount(l)) out.problems.push('count ' + s.id + ' ' + n);
      const average = cells / n;
      for (const p of s.parts) {
        out.minPiece = Math.min(out.minPiece, p.cells.length);
        out.maxRatio = Math.max(out.maxRatio, p.cells.length / average);
      }
    }
  }
  for (const v of PURE_VEHICLES) out.max = Math.max(out.max, makePureStage(v).parts.length);
  out.perLevel = out.perLevel.map(a => [Math.min(...a), Math.max(...a)]);
  return out.problems ? Object.assign(out) : out;
})()
`, context);
console.log(JSON.stringify({ counts: design.counts, perLevel: design.perLevel, hardest: design.max, minPiece: design.minPiece, maxRatio: design.maxRatio }));
expect('piece counts are 4 / 7 / 10 / 12 / 15', JSON.stringify(design.counts) === JSON.stringify([4, 7, 10, 12, 15]));
expect('hardest board is 15 pieces or fewer', design.max <= 15, String(design.max));
expect('MASTER is exactly 15 pieces', design.perLevel[4][0] === 15 && design.perLevel[4][1] === 15, JSON.stringify(design.perLevel[4]));
expect('every level keeps its piece count', JSON.stringify(design.perLevel) ===
  JSON.stringify([[4, 4], [7, 7], [10, 10], [12, 12], [15, 15]]), JSON.stringify(design.perLevel));
expect('piece count follows the level', design.problems.length === 0, design.problems.slice(0, 6).join(', '));
expect('no sliver pieces', design.minPiece >= 3, String(design.minPiece));
expect('pieces are within 2x of the board average', design.maxRatio <= 2.02, design.maxRatio.toFixed(2));

/* ---------- 2. free / PRO boundary ---------- */
const rules = vm.runInContext(`
(() => {
  const out = [];
  for (const v of VEHICLES) {
    const empty = {};
    const half = { [v.id + '-0']: true };
    const beginner = { [v.id + '-0']: true, [v.id + '-1']: true };
    out.push({
      id: v.id,
      free: [0,1,2,3,4].map(l => levelUnlocked(empty, v.id, l, false)),
      half: [0,1,2,3,4].map(l => levelUnlocked(half, v.id, l, false)),
      beginner: [0,1,2,3,4].map(l => levelUnlocked(beginner, v.id, l, false)),
      pro: [0,1,2,3,4].map(l => levelUnlocked(empty, v.id, l, true)),
      parkExp: parkCleared({ [v.id + '-3']: true }, v.id),
      parkMaster: parkCleared({ [v.id + '-4']: true }, v.id),
      parkHard: parkCleared({ [v.id + '-2']: true }, v.id),
      parkEasy: parkCleared({ [v.id + '-0']: true }, v.id),
      cardFree: collectionUnlocked({ [v.id + '-3']: true }, v.id, false),
      cardPro: collectionUnlocked(empty, v.id, true),
      tier: [0,1,2,3,4].map(tierOfLevel)
    });
  }
  return out;
})()
`, context);
expect('100 rule rows', rules.length === 100);
let ruleErrors = [];
for (const r of rules) {
  if (JSON.stringify(r.free) !== JSON.stringify([true, true, false, false, false])) ruleErrors.push('free ' + r.id);
  if (JSON.stringify(r.half) !== JSON.stringify([true, true, false, false, false])) ruleErrors.push('half ' + r.id);
  if (JSON.stringify(r.beginner) !== JSON.stringify([true, true, true, true, false])) ruleErrors.push('beginner ' + r.id);
  if (JSON.stringify(r.pro) !== JSON.stringify([true, true, true, true, true])) ruleErrors.push('pro ' + r.id);
  if (JSON.stringify(r.tier) !== JSON.stringify([0, 0, 1, 1, 2])) ruleErrors.push('tier ' + r.id);
  if (!r.parkExp) ruleErrors.push('park expert ' + r.id);
  if (!r.parkMaster) ruleErrors.push('park master ' + r.id);
  if (r.parkHard) ruleErrors.push('park hard ' + r.id);
  if (r.parkEasy) ruleErrors.push('park easy ' + r.id);
  if (!r.cardFree) ruleErrors.push('card ' + r.id);
  if (!r.cardPro) ruleErrors.push('card pro ' + r.id);
}
expect('free/PRO boundary', ruleErrors.length === 0, ruleErrors.slice(0, 5).join(', '));
expect('the park follows the two hardest levels only',
  vm.runInContext("parkCleared({}, 'car') === false && parkCleared({ 'car-2': true }, 'car') === false && parkCleared({ 'car-0': true }, 'car') === false && parkCleared({ 'car-3': true }, 'car') === true && parkCleared({ 'car-4': true }, 'car') === true", context));
expect('the collection card needs EXPERT or MASTER, or PRO',
  vm.runInContext("collectionUnlocked({}, 'car', false) === false && collectionUnlocked({ 'car-2': true }, 'car', false) === false && collectionUnlocked({ 'car-3': true }, 'car', false) === true && collectionUnlocked({ 'car-4': true }, 'car', false) === true && collectionUnlocked({}, 'car', true) === true", context));

/* ---------- 3. StoreKit product and ¥200 price table ---------- */
expect('PRO product id', vm.runInContext('PRO_PRODUCT_ID', context) === 'jp.signlink.PentoVehicles.pro');
expect('Japan price is ¥200', vm.runInContext("priceFallback('ja')", context) === '¥200');
const langs = vm.runInContext('LANGUAGE_KEYS', context);
expect('12 languages', langs.length === 12 && new Set(langs).size === 12, langs.join(','));
for (const lang of langs) {
  expect('price fallback ' + lang, Boolean(vm.runInContext(`priceFallback(${JSON.stringify(lang)})`, context)));
}

/* ---------- 4. every tr() key exists in all ten translated languages ---------- */
const locales = vm.runInContext('LOCALES', context);
const appSrc = fs.readFileSync(path.join(__dirname, 'app.js'), 'utf8');
const trKeys = new Set();
const re = /tr\('((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\)/g;
let m;
while ((m = re.exec(appSrc))) trKeys.add(m[2]);
let i18nErrors = [];
for (const lang of langs.slice(2)) {
  for (const key of trKeys) {
    const value = locales[lang] ? locales[lang][key] : null;
    if (!value || !value.trim()) i18nErrors.push(lang + ':' + key);
  }
}
expect('all tr() keys translated', i18nErrors.length === 0, i18nErrors.slice(0, 6).join(' | '));
const keySets = langs.slice(2).map((lang) => Object.keys(locales[lang]).sort().join('\n'));
expect('same key set in every language', new Set(keySets).size === 1);

/* ---------- 4b. PRO copy matches what the app actually does ---------- */
const PRO_COPY = [
  '上級（MASTER）ステージ100面',
  'EXPERT／MASTERクリアでコレクション解放＆パークが賑やかに！',
  '中級ステージもPROですぐに解放',
  '広告なし・追加課金なし',
];
for (const line of PRO_COPY) expect('PRO copy: ' + line, appSrc.includes(line));
expect('no whole-book PRO claim', !appSrc.includes('図鑑の写真100枚すべて') && !appSrc.includes('図鑑のすべてを解放') && !appSrc.includes('図鑑が解放'));
expect('book stays free', appSrc.includes("mode==='collection'&&!collected(v)"));
expect('the collection card follows the park rule', appSrc.includes('function collected(v){return typeof collectionUnlocked==='));
expect('the park draws the collection rule', appSrc.includes('const owned=VEHICLES.filter(inPark);') && appSrc.includes('function inPark(v){return typeof parkCleared==='));
expect('the park rule never consults a purchase', (() => {
  const progSrc = fs.readFileSync(path.join(__dirname, 'progression.js'), 'utf8');
  const body = progSrc.slice(progSrc.indexOf('function parkCleared'), progSrc.indexOf('function collectionUnlocked'));
  return body.includes('PARK_LEVELS.some') && !body.includes('proOwned');
})());
expect('the difficulty screen marks both hardest levels', appSrc.includes('PARK_LV.includes(i)'));
expect('no HARD-era collection copy left', !appSrc.includes('HARDクリアで') && !appSrc.includes('HARDをクリアすると'));

/* ---------- 5. no real brand or trademark in vehicle names ---------- */
const BRANDS = [
  'toyota', 'honda', 'nissan', 'mercedes', 'benz', 'bmw', 'audi', 'porsche', 'ferrari',
  'lamborghini', 'boeing', 'airbus', 'tesla', 'segway', 'caterpillar', 'komatsu', 'yanmar',
  'kawasaki', 'yamaha', 'suzuki', 'subaru', 'mitsubishi', 'hino', 'isuzu', 'volvo', 'scania',
  'john deere', 'new holland', 'kubota', 'hitachi', 'jeep', 'harley', 'ducati', 'piaggio',
  'vespa', 'shinkansen', 'jet ski', 'seadoo', 'lego',
  'トヨタ', 'ホンダ', '日産', 'メルセデス', 'ベンツ', 'ポルシェ', 'フェラーリ', 'ランボルギーニ',
  'ボーイング', 'エアバス', 'テスラ', 'セグウェイ', 'キャタピラー', 'コマツ', 'ヤンマー',
  'カワサキ', 'ヤマハ', 'スズキ', 'スバル', '三菱', '日野', 'いすゞ', 'ボルボ', 'スカニア',
  'クボタ', '日立', 'ジープ', 'ベスパ', '新幹線', 'のぞみ', 'はやぶさ', 'レゴ',
];
const brandHits = vm.runInContext(`
(() => {
  const hits = [];
  const text = VEHICLES.map(v => [v.ja, v.en, v.descJa, v.descEn].join(' ')).join(' \\n').toLowerCase();
  const list = ${JSON.stringify(BRANDS)};
  for (const brand of list) if (text.includes(brand)) hits.push(brand);
  return hits;
})()
`, context);
expect('no brand names', brandHits.length === 0, brandHits.join(', '));
const display = vm.runInContext('VEHICLES.map(v => v.en).join(" ")', context);
expect('display names are common nouns', !/\b[A-Z]{2,}\b/.test(display), display.slice(0, 80));

/* ---------- 6. the 3D vehicle park ---------- */
const parkSrc = fs.readFileSync(path.join(__dirname, 'park3d.js'), 'utf8');
const parkCtx = vm.createContext({ console, window: {} });
vm.runInContext(parkSrc, parkCtx);
expect('park3d loads without WebGL', parkCtx.window.Park3D && parkCtx.window.Park3D.available === false);
expect('park3d mount falls back to null', parkCtx.window.Park3D.mount(null) === null);
expect('park3d ships no remote asset', !/https?:\/\//.test(parkSrc));
for (const zone of ['city', 'homes', 'works', 'rail', 'airport', 'harbor', 'space']) {
  expect('park district ' + zone, parkSrc.includes("key: '" + zone + "'") && parkSrc.includes(zone + ':'));
}
const three = path.join(__dirname, 'assets', 'vendor', 'three.min.js');
expect('three bundled offline', fs.existsSync(three) && fs.statSync(three).size > 400000);
const threeCtx = vm.createContext({ console, self: {}, window: {}, exports: {} });
threeCtx.exports = threeCtx;
vm.runInContext(fs.readFileSync(three, 'utf8'), threeCtx);
expect('three revision matches the series', String(threeCtx.THREE.REVISION) === '149', String(threeCtx.THREE.REVISION));
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
expect('index loads three before the park', html.indexOf('assets/vendor/three.min.js') > 0 && html.indexOf('park3d.js') > html.indexOf('assets/vendor/three.min.js'));
expect('index loads the park before the app', html.indexOf('park3d.js') < html.indexOf('app.js'));
const sw = fs.readFileSync(path.join(__dirname, 'sw.js'), 'utf8');
expect('service worker precaches the park', sw.includes("'./park3d.js'") && sw.includes("'./assets/vendor/three.min.js'"));

/* ---------- 7. one version everywhere, and nothing else in the bundle ---------- */
const pkgJson = JSON.parse(fs.readFileSync(path.join(__dirname, 'package.json'), 'utf8'));
const settingsMatch = appSrc.match(/tr\('バージョン ([0-9.]+)','Version ([0-9.]+)'\)/);
expect('settings shows a version', Boolean(settingsMatch));
expect('settings ja and en agree', Boolean(settingsMatch) && settingsMatch[1] === settingsMatch[2],
  settingsMatch ? settingsMatch[1] + ' / ' + settingsMatch[2] : '');
const settingsVersion = settingsMatch ? settingsMatch[1] : '';
expect('settings version is package.json version', settingsVersion === pkgJson.version,
  settingsVersion + ' vs ' + pkgJson.version);
const pbx = fs.readFileSync(path.join(__dirname, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj'), 'utf8');
const marketing = [...pbx.matchAll(/MARKETING_VERSION = ([0-9.]+);/g)].map((m) => m[1]);
const buildNumbers = [...pbx.matchAll(/CURRENT_PROJECT_VERSION = (\d+);/g)].map((m) => m[1]);
expect('iOS MARKETING_VERSION matches package.json',
  marketing.length > 0 && marketing.every((v) => v === pkgJson.version), marketing.join(','));
expect('iOS build number is numeric',
  buildNumbers.length > 0 && buildNumbers.every((v) => Number(v) > 0), buildNumbers.join(','));
expect('locales carry the same version string',
  fs.readFileSync(path.join(__dirname, 'locales.js'), 'utf8').includes('Version ' + pkgJson.version + '|'));
const maker = fs.readFileSync(path.join(__dirname, 'tools', 'make-www.mjs'), 'utf8');
expect('no preview HTML ships in the bundle', !/PENTO-VEHICLES-v[0-9]/.test(maker));
expect('www is built, never committed',
  fs.readFileSync(path.join(__dirname, '.gitignore'), 'utf8').split('\n').includes('www/'));
const bgm = fs.readdirSync(path.join(__dirname, 'assets', 'audio'));
expect('only the compressed BGM ships', bgm.length === 1 && bgm[0].endsWith('.m4a'), bgm.join(','));
expect('the lossless BGM master stays out of the bundle',
  fs.existsSync(path.join(__dirname, 'assets', 'audio-src', 'town-theme-master.wav')));

console.log(failures.length ? `FAILED ${failures.length}\n- ` + failures.join('\n- ') : 'UNIT TESTS PASS');
if (failures.length) process.exit(1);
