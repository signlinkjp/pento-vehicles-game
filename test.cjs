const fs = require('node:fs'), vm = require('node:vm');

const context = vm.createContext({ console });
for (const file of ['data.js', 'engine.js', 'pure.js']) {
  vm.runInContext(fs.readFileSync(__dirname + '/' + file, 'utf8'), context);
}

// Every vehicle board (100 vehicles x 5 levels) and every pure pentomino board
// (15 boards of 60 cells) must generate a connected silhouette, connected
// pieces, a solvable reference placement, an unsolved start state, and a
// placement that is rejected while a piece is missing.
vm.runInContext(`
let report = [], errors = [], ids = new Set();
function fail(what, id) { errors.push(what + ' ' + id); }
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
console.log(JSON.stringify({
  vehicles: VEHICLES.length,
  vehicleBoards: report.length,
  pureBoards: pureReport.length,
  boardCells: [Math.min(...report.map(r => r[1])), Math.max(...report.map(r => r[1]))],
  piecesPerBoard: [Math.min(...report.map(r => r[2])), Math.max(...report.map(r => r[2]))],
  pureDims: pureReport.map(r => r.split(' ')[1]),
  errors: errors.slice(0, 10),
  errorCount: errors.length
}));
if (errors.length) process.exit(1);
`, context);
