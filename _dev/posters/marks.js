// The spray can's later marks, drawn by code (the owner, 4 December: "can you make the rest of the
// remaining art yourself?"), from the list in IMAGE_PROMPTS.md.
// Run: node marks.js OUTDIR [name]   (512 x 512, see-through, for materials/livingcity/graffiti/)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { FILTERS, lambda, scrawl, WHITE, ORANGE, BLACK } = require('./art3.js');

const NAVY = '#33558f', RUST = '#b5432b', YELLOW = '#f3c94a';
const st = col => `fill="none" stroke="${col}" stroke-linecap="round" stroke-linejoin="round"`;
const spray = (d, col, w) => `<path d="${d}" ${st(col)} stroke-width="${w * 1.9}" opacity=".28" filter="url(#over)"/><path d="${d}" ${st(col)} stroke-width="${w}" filter="url(#spray)"/>`;
// sprayed words with their overspray as a soft haze round the letters (art3's own haze is a box at this size)
const words = w => {
  const s = scrawl(w).replace(/<g [^>]*filter="url\(#over\)">.*?<\/g>/, '');
  return `<g opacity=".2" filter="url(#haze)">${s.replace(/ filter="url\(#spray\)"/, '')}</g>` + s;
};
// a marker pen: a thin line, no haze, no runs
const marker = w => scrawl(w).replace(/<g [^>]*filter="url\(#over\)">.*?<\/g>/, '').replace(/<\/g><path d="M[^>]*\/>(?:<path d="M[^>]*\/>)*<\/g>$/, '</g></g>')
  .replace(/stroke-width="([\d.]+)">/, (m, v) => `stroke-width="${(v * 0.62).toFixed(2)}">`);
const run = (x, y, len, w, col) => `<path d="M${x},${y} L${x},${y + len}" ${st(col)} stroke-width="${w}" filter="url(#spray)"/>`;
// neat stencilled letters: a heavy type, each letter cut through by the stencil's bridge
function stencil(txt, cx, y, size, col, id) {
  const cw = size * 0.6, x0 = cx - txt.length * cw / 2;
  let bars = '';
  for (let i = 0; i < txt.length; i++) if (txt[i] !== ' ') bars += `<rect x="${(x0 + (i + 0.5) * cw - size * 0.035).toFixed(1)}" y="${y - size}" width="${(size * 0.07).toFixed(1)}" height="${size * 1.3}" fill="#000"/>`;
  const t = `<text x="${cx}" y="${y}" text-anchor="middle" font-family="JetBrains Mono" font-weight="800" font-size="${size}" fill="${col}">${txt}</text>`;
  return `<mask id="${id}"><rect width="768" height="768" fill="#fff"/>${bars}</mask>` +
    `<g opacity=".25" filter="url(#over)">${t}</g><g mask="url(#${id})" filter="url(#spray)">${t}</g>`;
}

// (drawn on a 768 grid, as the posters' sprayed words are; SHRINK: brought in from the edges, so nothing is cut off)
const SHRINK = { resident: 0.9, counted: 0.86, who: 0.9 };
const MARKS = {
  // "RESIDENT 0431", neat and official, struck through; HAS A NAME by hand under it
  resident: () => stencil('RESIDENT', 384, 236, 124, NAVY, 'm1') + stencil('0431', 384, 400, 180, NAVY, 'm2') +
    spray('M40,470 Q330,330 728,150', RUST, 34) + run(214, 404, 70, 9, RUST) + run(520, 268, 96, 8, RUST) +
    words(['HAS A NAME', 384, 630, 150, 0, WHITE, { run: 0.3 }]),
  // tall hurried house paint
  counted: () => words(['THEY', 250, 210, 200, 0, WHITE, { run: 1.1 }]) + words(['COUNTED', 384, 420, 200, 0, WHITE, { run: 1.1 }]) +
    words(['WRONG', 400, 640, 240, 0, WHITE, { run: 0.45 }]),
  // the one lit window, someone in it
  window: () => {
    const pane = (x, y) => `<rect x="${x}" y="${y}" width="178" height="218" fill="${YELLOW}"/>`;
    const panes = pane(196, 140) + pane(394, 140) + pane(196, 378) + pane(394, 378);
    const figure = `<circle cx="384" cy="352" r="62" fill="${BLACK}"/><path d="M262,596 Q270,446 384,430 Q498,446 506,596Z" fill="${BLACK}"/>`;
    return `<g opacity=".22" filter="url(#over)">${panes}</g><g filter="url(#spray)">${panes}</g><g filter="url(#spray)">${figure}</g>` +
      run(230, 596, 54, 8, YELLOW) + run(470, 596, 88, 9, YELLOW) + run(548, 596, 40, 7, YELLOW);
  },
  // a marker pen at shoulder height, the question mark gone over three times
  who: () => marker(['WHO IS', 330, 300, 190, 0, BLACK]) + marker(['0398', 320, 520, 190, 0, BLACK]) +
    marker(['?', 660, 520, 250, 0, BLACK]) + marker(['?', 666, 514, 250, 0, BLACK]) + marker(['?', 656, 526, 250, 0, BLACK]),
  // the ration line: seven alike, the fourth painted out
  ration: () => {
    const man = x => `<circle cx="${x}" cy="300" r="27"/><path d="M${x - 34},520 L${x - 34},372 Q${x - 34},338 ${x},338 Q${x + 34},338 ${x + 34},372 L${x + 34},520Z"/>`;
    let men = '';
    for (let i = 0; i < 7; i++) if (i !== 3) men += man(84 + i * 100);
    const out = `<path d="M338,246 L432,252 L436,540 L330,534Z" fill="${RUST}"/>`;
    return `<g fill="${NAVY}" opacity=".22" filter="url(#over)">${men}</g><g fill="${NAVY}" filter="url(#spray)">${men}</g>` +
      `<g opacity=".25" filter="url(#over)">${out}</g><g filter="url(#brush)">${out}</g>` + run(352, 532, 80, 10, RUST) + run(404, 536, 46, 8, RUST);
  },
};

(async () => {
  const out = process.argv[2] || path.join(__dirname, 'out');
  const only = process.argv[3];
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const pg = await browser.newPage({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 1 });
  for (const [name, draw] of Object.entries(MARKS)) {
    const svg = `<g transform="translate(384,372) scale(${SHRINK[name] || 1}) translate(-384,-384)">${draw()}</g>`; // (every mark is drawn every time, so each keeps its own hand whichever is asked for)
    if (only && only !== name) continue;
    await pg.setContent(`<!doctype html><html><head><style>html,body{margin:0;background:transparent}svg{display:block}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 768 768"><defs>${FILTERS}<filter id="haze" filterUnits="userSpaceOnUse" x="-100" y="-100" width="968" height="968"><feGaussianBlur stdDeviation="9"/></filter></defs>${svg}</svg></body></html>`);
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(out, name + '.png'), omitBackground: true });
  }
  await browser.close();
})();
