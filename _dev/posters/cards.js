// The resident's identity card, drawn by code (the owner, 4 December: "Yes to all of these"), from the list in
// IMAGE_PROMPTS.md: the back of the papers card (cl_livingcity_intake.lua writes the name, number and block on
// it), and its red twin for someone the registry has no record of. 720 x 380 (the card on screen is 360 x 190),
// for materials/livingcity/ui/idcard.jpg and idcard_none.jpg.
// Run: node cards.js OUTDIR [name]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { P, R, G, emblem } = require('./lib.js');
const { E, L, T, rng } = require('./dreamkit.js');

const W = 720, H = 380;
const wear = n => `
<defs>
  <filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${n * 7}"/><feColorMatrix values="0 0 0 0 0.12  0 0 0 0 0.11  0 0 0 0 0.09  0 0 0 -1.5 1.0"/></filter>
  <filter id="dirt" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="4" seed="${n * 13 + 5}"/><feColorMatrix values="0 0 0 0 0.22  0 0 0 0 0.17  0 0 0 0 0.1  0 0 0 2.6 -1.45"/></filter>
  <radialGradient id="edge" cx="50%" cy="50%" r="75%"><stop offset="70%" stop-color="#2a2015" stop-opacity="0"/><stop offset="100%" stop-color="#2a2015" stop-opacity=".4"/></radialGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset=".58" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<rect width="${W}" height="${H}" filter="url(#dirt)" opacity=".28" style="mix-blend-mode:multiply"/>
<rect width="${W}" height="${H}" fill="url(#edge)" style="mix-blend-mode:multiply"/>
<rect width="${W}" height="${H}" filter="url(#grain)" opacity=".45" style="mix-blend-mode:multiply"/>
<rect width="${W}" height="${H}" fill="url(#sheen)"/>`;

// (the laminate's scratches)
const scratches = seed => { const r = rng(seed); let s = ''; for (let i = 0; i < 26; i++) { const x = r() * W, y = 70 + r() * (H - 80), a = r() * 0.5 - 0.25, len = 30 + r() * 150; s += L(`M${x.toFixed(0)},${y.toFixed(0)} l${(Math.cos(a) * len).toFixed(0)},${(Math.sin(a) * len).toFixed(0)}`, r() > 0.5 ? '#fff' : '#3a3228', 0.6 + r() * 0.9, `opacity="${(0.12 + r() * 0.2).toFixed(2)}"`); } return s; };
// (the security print behind the fields: fine waves)
const waves = col => { let s = ''; for (let i = 0; i < 16; i++) { const y = 76 + i * 19; s += `<path d="M0,${y} q30,-10 60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0" stroke="${col}" stroke-width="1.4" fill="none" opacity=".22"/>`; } return s; };
const barcode = (x, y, w, h, col, seed) => { const r = rng(seed); let s = '', cx = x; while (cx < x + w - 6) { const bw = 2 + Math.floor(r() * 3) * 2; s += R(cx, y, bw, h, col); cx += bw + 2 + Math.floor(r() * 3) * 2; } return s; };
// (the photograph: nobody yet)
const photo = (bg, fig) => R(536, 80, 160, 196, '#2a2a2a', 'opacity=".5"') + R(540, 84, 152, 188, bg) +
  `<clipPath id="ph"><rect x="540" y="84" width="152" height="188"/></clipPath><g clip-path="url(#ph)">` + E(616, 158, 36, 44, fig) + P('M548,272 C552,214 584,206 616,206 C648,206 680,214 684,272Z', fig) + `</g>`;

const CARDS = {
  idcard: () => {
    const PAPER = '#d6ceb4', NAVY = '#3c5064', INK = '#33414f', RUST = '#b8432c';
    let s = R(0, 0, W, H, PAPER) + waves(NAVY) + G('translate(190,100) scale(4.6)', `<g opacity=".09">${emblem(0, 0, 1, NAVY)}</g>`);
    s += R(0, 0, W, 60, NAVY) + R(0, 60, W, 5, RUST);
    s += photo('#a9a79c', '#7f7d74') + barcode(524, 300, 172, 52, INK, 9) + emblem(470, 296, 1.5, RUST);
    return s + scratches(3) + wear(51);
  },
  // no record: the same card in the registry's red, struck through
  idcard_none: () => {
    const PAPER = '#dcc3b0', RED = '#8f2a1c', INK = '#5a2018';
    let s = R(0, 0, W, H, PAPER) + waves(RED) + R(0, 0, W, 60, RED) + R(0, 60, W, 5, '#33414f');
    s += photo('#b5a79c', '#93857b') + L('M540,84 L692,272 M692,84 L540,272', RED, 9) + barcode(524, 300, 172, 52, INK, 11);
    for (let i = 0; i < 4; i++) s += R(28, 150 + i * 44, i % 2 ? 300 : 420, 14, INK, 'opacity=".28"');
    s += G('rotate(-7 280 240)', `<rect x="34" y="176" width="470" height="118" rx="8" fill="none" stroke="${RED}" stroke-width="10" opacity=".85"/>` + T(269, 272, 'NO RECORD', 84, RED, 'opacity=".85" textLength="430" lengthAdjust="spacingAndGlyphs"'));
    return s + scratches(4) + wear(52);
  },
};

if (require.main === module) (async () => {
  const out = process.argv[2] || path.join(__dirname, 'out'), only = process.argv[3];
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const pg = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  for (const [name, draw] of Object.entries(CARDS)) {
    if (only && only !== name) continue;
    await pg.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#000;overflow:hidden}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${draw()}</svg></body></html>`);
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(out, name + '.png') });
  }
  await browser.close();
})();

module.exports = { CARDS };
