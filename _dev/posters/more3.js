// More posters, batch 4 (the owner, 5 December): papers, unit, thanks for the Director's roll, and the
// Resistance's rebel_count. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, officer, citizen, reader, adminBust, TONES } = require('./lib.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const CARD = '#f2eee4', GOLD = '#d9c27c';

// HAVE YOUR PAPERS READY: a card held up to a unit
ART.papers = () => {
  let s = R(0, 0, 720, 620, C.red) + rays(236, 300, 30, 1000, C.redD, 0, 360);
  s += officer(410, 44, 2.3, { lens: C.cyan });
  let card = R(92, 192, 318, 208, C.ink) + R(100, 200, 302, 192, CARD) + R(100, 200, 302, 46, C.slate) + emblem(112, 207, 0.74, C.cyan);
  card += R(160, 213, 150, 8, C.paper) + R(160, 229, 100, 6, C.steel);
  card += R(116, 262, 92, 114, C.steel2) + `<circle cx="162" cy="304" r="24" fill="${C.slate}"/>` + P('M122,376 C124,336 200,336 202,376Z', C.slate);
  card += R(226, 266, 156, 12, C.ink) + R(226, 290, 120, 9, C.steel) + R(226, 308, 150, 9, C.steel) + R(226, 326, 96, 9, C.steel);
  let x = 226;
  for (const w of [6, 3, 9, 4, 3, 7, 5, 3, 10, 4, 6, 3, 8]) { card += R(x, 348, w, 28, C.ink); x += w + 5; }
  card += `<circle cx="356" cy="322" r="27" fill="none" stroke="${C.red}" stroke-width="5" opacity=".85"/>` + emblem(345, 309, 0.56, C.red);
  // the hand that holds it: a thumb over the card, a sleeve below
  let hand = P('M146,448 L278,436 L336,720 L92,720Z', C.blue) + P('M146,448 L278,436 L282,460 L150,474Z', C.blueD);
  hand += P('M152,400 L264,400 L272,450 L160,464Z', C.paper) + P('M204,350 L214,358 L214,404 L204,404Z', C.steel2);
  hand += P('M158,404 L166,340 L190,330 L206,344 L204,404Z', C.paper) + P('M172,344 L190,336 L199,346 L197,362 L174,364Z', C.steel2);
  s += G('rotate(-8 250 300)', card + hand);
  return s;
};

// YOUR UNIT IS YOUR FRIEND: a unit and a citizen, side by side, his hand on their shoulder
ART.unit = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(330, 268, 30, 1000, C.slate2, 0, 360);
  s += `<circle cx="330" cy="268" r="250" fill="${C.paper}"/><circle cx="330" cy="268" r="228" fill="${C.warm}" opacity=".5"/>`;
  s += R(0, 578, 720, 42, C.ink);
  s += officer(196, 36, 1.2, { lens: C.cyan });
  s += P('M318,172 L342,180 L456,232 L446,262 L316,214Z', C.slate);
  s += citizen(286, 106, 2.2, { tone: 0 });
  s += P('M416,230 L458,238 L464,266 L452,278 L414,262Z', C.ink);
  s += `<path d="M428,240 L426,264 M439,242 L438,269 M450,245 L450,273" stroke="${C.slate3}" stroke-width="3" fill="none"/>`;
  return s;
};

// THANK YOUR ADMINISTRATOR: her, and the city looking up at her
ART.thanks = () => {
  let s = R(0, 0, 720, 620, C.warm) + rays(360, 236, 32, 1000, GOLD, 0, 360);
  s += `<circle cx="360" cy="236" r="206" fill="${C.red}"/><circle cx="360" cy="236" r="186" fill="${C.redD}" opacity=".4"/>`;
  s += G('translate(173,14) scale(2.2)', adminBust({ pin: C.red }));
  [-24, 64, 152, 240, 328, 416, 504, 592, 680].forEach((x, i) => {
    const tone = [0, 2, 1, 3, 0, 2, 1, 3, 0][i], t = TONES[tone], y = 500 + (i % 2) * 14;
    if (i % 2 === 0) s += P(`M${x + 58},${y + 84} L${x + 78},${y + 80} L${x + 98},${y - 8} L${x + 82},${y - 12}Z`, t.b) + P(`M${x + 80},${y - 10} L${x + 100},${y - 6} L${x + 104},${y - 38} L${x + 86},${y - 42}Z`, t.skin);
    s += reader(x, y, 1.1, tone, i % 3 === 1);
  });
  return s;
};

const POSTERS = [
  { id: 'papers', n: 27, accent: 'red', head: [['HAVE YOUR', 120], ['PAPERS READY', 90]],
    small: ['A citizen without papers is a stranger;', 'strangers are detained.'] },
  { id: 'unit', n: 28, accent: 'cyan', head: [['YOUR UNIT IS', 90], ['YOUR FRIEND', 98]],
    small: ['Civil Protection keeps your block safe;', 'thank a unit today.'] },
  { id: 'thanks', n: 29, accent: 'red', head: [['THANK YOUR', 108], ['ADMINISTRATOR', 83]],
    small: ['She gave you everything you have;', 'a little gratitude isn’t much to ask.'] },
];

Object.assign(res.DEFACE, {
  papers: { strike: [0, 1], words: [['BURN', 384, 180, 160, -6, WHITE], ['THEM', 384, 590, 170, -6, WHITE]], lam: [300, 330, 1.1, -8] },
  unit: { strike: [1], words: [['NO FRIEND', 384, 360, 124, -6, ORANGE], ['OF OURS', 384, 520, 140, -6, ORANGE]], lam: [650, 120, 0.9, 8] },
  thanks: { words: [['FOR', 384, 300, 170, -6, BLACK], ['NOTHING', 384, 480, 150, -6, BLACK]], lam: [660, 590, 0.9, 8] },
});

// their own: THEY COUNTED WRONG
res.REBEL.rebel_count = { paper: NEWS, art: () => {
  const group = (x, y, h, col) => {
    let g = '';
    for (let i = 0; i < 4; i++) g += R(x + i * 38, y + (i % 2) * 6, 13, h - (i % 2) * 4, col, `transform="rotate(${(i * 37 % 7) - 3} ${x + i * 38} ${y + h / 2})"`);
    return g + `<path d="M${x - 16},${y + h * 0.78} L${x + 144},${y + h * 0.2}" stroke="${col}" stroke-width="13" stroke-linecap="round"/>`;
  };
  let s = `<g filter="url(#brush)">`;
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) s += group(76 + c * 170, 78 + r * 168, 124, r === 2 && c === 3 ? ORANGE : BLACK);
  // and the ones they missed
  for (let i = 0; i < 17; i++) s += R(34 + i * 43, 590 + (i * 53 % 17), 13, 96 - (i * 31 % 13), ORANGE, `transform="rotate(${(i * 29 % 9) - 4} ${34 + i * 43} 640)"`);
  s += '</g>';
  s += stencil('THEY COUNTED', 384, 796, 84, BLACK) + stencil('WRONG', 384, 938, 134, ORANGE) + stencil('WRONG', 384, 938, 134, ORANGE);
  s += typed('There are more of us than they think.', 384, 996, 24);
  return s; }, lam: [694, 900, 0.5, 8] };

module.exports = { ART, POSTERS };
