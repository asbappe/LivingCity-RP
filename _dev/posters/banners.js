// The propaganda dreams' banners, drawn by code (the owner, 4 December: "can you make the rest of the
// remaining art yourself?"), from the list in IMAGE_PROMPTS.md: full pictures, no poster frame, 768 x 1024,
// for materials/livingcity/posters/dream_<name>banner.jpg. A dream hangs its own on a billboard at each
// side (LC.DreamBanners, sv_livingcity_dreamposters.lua), as Record Harvest hangs the owner's.
// Run: node banners.js OUTDIR [name]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { C, P, R, G, rays, emblem, head, childHead, worker, adminBust } = require('./lib.js');
const { E, L, T, rose, gear, skyline, rng } = require('./dreamkit.js');

const CREAM = '#e9dfc6', NAVY = '#1c2b40', NAVY2 = '#27405e', RUST = '#b8432c', RUSTD = '#8a2f1f';

// the paper's wear, over everything
const wear = n => `
<defs>
  <filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="${n * 7}"/><feColorMatrix values="0 0 0 0 0.12  0 0 0 0 0.11  0 0 0 0 0.09  0 0 0 -1.6 1.05"/></filter>
  <filter id="specks" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="1" seed="${n * 5 + 1}"/><feColorMatrix values="0 0 0 0 0.87  0 0 0 0 0.84  0 0 0 0 0.76  0 0 0 14 -10.2"/></filter>
  <filter id="dirt" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.02 0.035" numOctaves="4" seed="${n * 13 + 5}"/><feColorMatrix values="0 0 0 0 0.2  0 0 0 0 0.16  0 0 0 0 0.1  0 0 0 2.8 -1.5"/></filter>
  <radialGradient id="edge" cx="50%" cy="50%" r="72%"><stop offset="62%" stop-color="#2a2015" stop-opacity="0"/><stop offset="100%" stop-color="#2a2015" stop-opacity=".45"/></radialGradient>
</defs>
<rect width="768" height="1024" filter="url(#specks)" opacity=".7"/>
<rect width="768" height="1024" filter="url(#dirt)" opacity=".2" style="mix-blend-mode:multiply"/>
<rect width="768" height="1024" fill="url(#edge)" style="mix-blend-mode:multiply"/>
<rect width="768" height="1024" filter="url(#grain)" opacity=".5" style="mix-blend-mode:multiply"/>`;
const svg = (inner, extra = '') => `<svg xmlns="http://www.w3.org/2000/svg" width="768" height="1024" viewBox="0 0 768 1024" style="position:absolute;left:0;top:0;${extra}">${inner}</svg>`;
// a banner's cloth: a hem top and bottom, in the regime's colours
const hems = (col, line) => R(0, 0, 768, 46, col) + R(0, 46, 768, 6, line) + R(0, 972, 768, 6, line) + R(0, 978, 768, 46, col);

const BANNERS = {
  // Kneel Before Her (and Mirror, Mirror): her portrait on a towering banner, seen from below
  kneel: () => {
    const bg = R(0, 0, 768, 1024, NAVY) + rays(384, 400, 48, 1400, NAVY2, 0, 360) + rays(384, 400, 24, 1400, RUST, 0, 360, 'opacity=".22"') +
      `<circle cx="384" cy="400" r="270" fill="${CREAM}" opacity=".9"/><circle cx="384" cy="400" r="270" fill="none" stroke="${RUST}" stroke-width="14"/>`;
    // (leaned back, as a thing looked up at is: wide at the foot, narrow at the head)
    const her = `<div style="position:absolute;left:0;top:0;width:768px;height:1024px;perspective:1100px;perspective-origin:50% 100%">` +
      svg(G('translate(-92,-174) scale(5.6)', adminBust({ pin: RUST })), 'transform:rotateX(20deg);transform-origin:50% 100%') + `</div>`;
    return svg(bg) + her + svg(hems(RUST, CREAM) + emblem(354, 6, 0.78, CREAM) + wear(31));
  },
  // Roses for Her: the children bring her roses
  roses: () => {
    let s = R(0, 0, 768, 1024, CREAM) + rays(384, 300, 40, 1400, '#dccfae', 0, 360) + rays(384, 300, 20, 1400, RUST, 0, 360, 'opacity=".16"');
    s += G('translate(163,96) scale(2.6)', adminBust({ pin: RUST }));
    const kid = (x, flip, hair) => G(`translate(${x},640) scale(${flip ? -2.1 : 2.1},2.1)`,
      P('M-6,190 L14,128 L40,112 L70,112 L96,130 L108,190Z', NAVY2) + P('M40,112 L70,112 L96,130 L66,126Z', '#33557c') + childHead({ hair }) +
      P('M70,128 L96,134 L150,74 L132,60Z', '#33557c') + P('M132,60 L150,74 L160,60 L146,48Z', C.paper));
    const bunch = (x, y, lean) => {
      let b = '';
      for (const [dx, dy] of [[0, 0], [-40, 26], [38, 22], [-14, 58], [24, 62], [-58, 70], [62, 66]]) {
        b += L(`M${x + dx},${y + dy} L${x + lean},${y + 190}`, '#2f5d3a', 6) + rose(x + dx, y + dy, 2.2, RUST, RUSTD);
      }
      return b;
    };
    s += bunch(286, 560, 26) + bunch(482, 560, -26) + kid(-34, false, C.ink) + kid(802, true, '#6a4a2c');
    s += R(0, 950, 768, 74, NAVY);
    for (let i = 0; i < 16; i++) s += rose(24 + i * 48, 986, 1.3, RUST, RUSTD);
    return svg(s + wear(32));
  },
  // The Union Shift: a factory mural of heroic workers
  shift: () => {
    let s = R(0, 0, 768, 1024, RUST) + rays(384, 420, 44, 1500, '#c9553a', 0, 360) + `<circle cx="384" cy="420" r="210" fill="${CREAM}"/>`;
    // the works: sheds, chimneys and their smoke
    s += P('M0,470 L90,410 L90,470 L180,410 L180,470 L270,410 L270,470 L768,470 L768,640 L0,640Z', NAVY);
    for (const [x, h] of [[330, 250], [430, 310], [530, 220], [640, 280]]) {
      s += R(x, 470 - h, 44, h, NAVY) + R(x - 4, 470 - h, 52, 14, NAVY2);
      s += `<path d="M${x + 22},${470 - h} q40,-50 -10,-90 q-50,-40 20,-90 q50,-36 0,-80" stroke="${CREAM}" stroke-width="34" fill="none" stroke-linecap="round" opacity=".85"/>`;
    }
    s += gear(120, 880, 150, 14, NAVY, RUST) + gear(660, 930, 190, 16, NAVY, RUST) + gear(400, 990, 110, 12, NAVY2, CREAM);
    s += worker(40, 500, 0.84, { tone: 2, arm: 'out', hammer: true }) + worker(250, 440, 1.0, { tone: 1, arm: 'out', hammer: true }) + worker(470, 500, 0.84, { tone: 0, arm: 'out', hammer: true });
    s += hems(NAVY, CREAM);
    return svg(s + wear(33));
  },
  // The Newsreel: a title card, black and white
  newsreel: () => {
    const W = '#e8e6df', K = '#101010', M = '#8d8b85';
    let s = R(0, 0, 768, 1024, K) + rays(384, 400, 36, 1400, '#262626', 0, 360);
    s += `<rect x="44" y="44" width="680" height="936" fill="none" stroke="${W}" stroke-width="6"/><rect x="60" y="60" width="648" height="904" fill="none" stroke="${M}" stroke-width="2"/>`;
    // the world, and the city's mark across it
    s += `<circle cx="384" cy="400" r="220" fill="#1c1c1c" stroke="${W}" stroke-width="8"/>`;
    for (const ry of [70, 140, 200]) s += `<ellipse cx="384" cy="400" rx="220" ry="${ry}" fill="none" stroke="${M}" stroke-width="3"/><ellipse cx="384" cy="400" rx="${ry}" ry="220" fill="none" stroke="${M}" stroke-width="3"/>`;
    s += L('M164,400 L604,400 M384,180 L384,620', M, 3) + emblem(284, 285, 5, W);
    s += R(90, 690, 588, 150, W) + T(384, 800, 'NEWSREEL', 104, K, 'textLength="520" lengthAdjust="spacingAndGlyphs"');
    s += L('M150,880 L618,880', W, 4) + `<path d="M344,906 L384,890 L424,906 L384,922Z" fill="${W}"/>`;
    // the film: scratches down it, dust on it
    const r = rng(77);
    for (let i = 0; i < 16; i++) { const x = 30 + r() * 708; s += L(`M${x.toFixed(0)},${(r() * 300).toFixed(0)} l${(r() * 8 - 4).toFixed(1)},${(300 + r() * 700).toFixed(0)}`, W, 0.6 + r() * 1.4, `opacity="${(0.15 + r() * 0.4).toFixed(2)}"`); }
    for (let i = 0; i < 90; i++) s += E((r() * 768).toFixed(0), (r() * 1024).toFixed(0), (1 + r() * 4).toFixed(1), (1 + r() * 3).toFixed(1), r() > 0.4 ? W : K, `opacity="${(0.3 + r() * 0.5).toFixed(2)}"`);
    return svg(s + wear(34), 'filter:grayscale(1) contrast(1.08)');
  },
};

if (require.main === module) (async () => {
  const out = process.argv[2] || path.join(__dirname, 'out');
  const only = process.argv[3];
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const pg = await browser.newPage({ viewport: { width: 768, height: 1024 }, deviceScaleFactor: 1 });
  for (const [name, draw] of Object.entries(BANNERS)) {
    if (only && only !== name) continue;
    await pg.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#000;overflow:hidden}</style></head><body><div style="position:relative;width:768px;height:1024px;overflow:hidden">${draw()}</div></body></html>`);
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(out, 'dream_' + name + 'banner.png') });
  }
  await browser.close();
})();

module.exports = { BANNERS, svg, wear, hems, CREAM, NAVY, NAVY2, RUST, RUSTD };
