// More posters, batch 8 (the owner, 5 December): plate, smiling, counted for the Director's roll, and the
// Resistance's rebel_slow. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, citizen, TONES } = require('./lib.js');
const { E, L, T, gear } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad', WELL = '#d3cbb4', CRUMB = '#a8823f', TEETH = '#f6f2e6';

// CLEAN YOUR PLATE: an empty plate from above, the spoon beside it, the ration's wrapper, a few last crumbs
ART.plate = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(270, 366, 28, 1000, C.slate2, 0, 360);
  // the plate
  s += `<circle cx="280" cy="380" r="196" fill="${C.ink}" opacity=".4"/><circle cx="270" cy="366" r="194" fill="${C.paper}"/>`;
  s += `<circle cx="270" cy="366" r="140" fill="${WELL}"/><circle cx="270" cy="366" r="140" fill="none" stroke="${C.steel2}" stroke-width="5"/>`;
  s += `<path d="M150,300 A140,140 0 0 1 300,230" stroke="${C.paper}" stroke-width="9" fill="none" stroke-linecap="round" opacity=".9"/>`;
  // what is left on it
  for (const [x, y, k, a] of [[232, 356, 1.2, 10], [262, 392, 0.9, 40], [306, 350, 1.0, 70], [286, 424, 0.7, 20], [220, 410, 0.8, 55], [330, 398, 0.6, 30], [258, 330, 0.6, 80]])
    s += G(`translate(${x},${y}) rotate(${a}) scale(${k})`, P('M-8,-4 L2,-8 L9,-1 L5,7 L-6,6Z', CRUMB));
  // the spoon
  s += E(516, 232, 36, 52, C.ink, 'opacity=".35"') + R(504, 276, 22, 262, C.ink, 'opacity=".35" rx="9"');
  s += E(508, 224, 36, 52, C.steel2) + E(508, 228, 24, 38, C.steel) + R(497, 268, 22, 262, C.steel2, 'rx="9"') + R(504, 276, 6, 246, C.paper, 'opacity=".5"');
  // the ration's wrapper, torn open and empty
  s += G('translate(586,196) rotate(9)', [
    R(8, 12, 124, 232, C.ink, 'opacity=".35"'),
    P('M0,14 L14,0 L30,16 L46,2 L62,18 L78,4 L94,16 L110,2 L124,14 L124,232 L0,232Z', C.red),
    R(0, 150, 124, 40, C.paper), R(0, 198, 124, 8, C.redD),
    emblem(38, 50, 1.2, C.paper),
    P('M0,232 L124,232 L112,246 L10,244Z', C.redD),
  ].join(''));
  return s;
};

// KEEP SMILING: two rows of workers with the same smile, and the one who is not
const face = (x, y, k, tone, glad) => {
  const t = TONES[tone];
  let g = P('M-22,176 L-12,130 L26,110 L74,110 L112,130 L122,176Z', t.b) + P('M26,110 L74,110 L62,140 L38,140Z', t.bd);
  g += P('M22,20 L78,20 L90,46 L86,88 L66,112 L34,112 L14,88 L10,46Z', t.skin);
  g += P('M50,20 L78,20 L90,46 L86,88 L66,112 L50,112Z', t.sh, 'opacity=".4"');
  g += P('M6,40 L18,6 L82,6 L94,40 L50,32Z', t.bd) + R(6, 36, 88, 9, C.ink);
  if (glad) {
    g += L('M24,62 Q33,52 42,62', C.ink, 4.5) + L('M58,62 Q67,52 76,62', C.ink, 4.5);
    g += P('M20,74 Q50,82 80,74 Q50,118 20,74Z', C.ink) + P('M26,78 Q50,85 74,78 Q50,99 26,78Z', TEETH);
  } else {
    g += R(24, 58, 18, 6, C.ink) + R(58, 58, 18, 6, C.ink) + L('M22,50 L42,54', C.ink, 4) + L('M78,50 L58,54', C.ink, 4);
    g += L('M34,92 Q50,86 66,92', C.ink, 4.5);
  }
  return G(`translate(${x},${y}) scale(${k})`, g);
};
ART.smiling = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 330, 32, 1000, C.slate2, 0, 360);
  s += `<ellipse cx="360" cy="360" rx="380" ry="230" fill="${C.cyan}" opacity=".1"/>`;
  for (let i = 0; i < 4; i++) s += face(101 + i * 138, 166, 1.0, 2, true);
  for (let i = 0; i < 5; i++) s += face(20 + i * 138, 344, 1.25, i === 3 ? 1 : 0, i !== 3);
  // the one who is not: ringed, and an arrow down to them
  s += `<circle cx="496" cy="426" r="98" fill="none" stroke="${C.red}" stroke-width="13"/>`;
  s += P('M478,206 L514,206 L514,274 L536,274 L496,320 L456,274 L478,274Z', C.red);
  s += R(0, 584, 720, 36, C.ink);
  return s;
};

// STAND UP AND BE COUNTED: citizens in ranks, a number over each, the clerk's clipboard in front
ART.counted = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(300, 330, 36, 1000, PALE, 0, 360) + R(0, 560, 720, 60, C.steel2);
  const card = (cx, y, txt, size, col) => R(cx - size * 1.42, y - size * 1.02, size * 2.84, size * 1.3, '#efe9d8', `stroke="${C.ink}" stroke-width="3"`) + T(cx, y, txt, size, col);
  const nums = ['4071', '4072', '4073', '4074', '4075', '4076', '4077', '4078', '4079', '4080', '4081'];
  for (let i = 0; i < 6; i++) {
    const x = 22 + i * 106;
    s += citizen(x, 196, 0.86, { tone: 2, scarf: i === 1 || i === 4 }) + card(x + 34, 184, nums[i], 25, C.slate);
  }
  for (let i = 0; i < 5; i++) {
    const x = 6 + i * 128;
    s += citizen(x, 300, 1.2, { tone: i % 2, scarf: i === 2 }) + card(x + 48, 292, nums[6 + i], 32, C.red);
  }
  s += R(0, 576, 720, 44, C.ink);
  // the clerk's board: a list ticked off, one line still open
  let b = R(10, 14, 250, 330, C.ink, 'opacity=".3"') + R(0, 0, 250, 330, '#6f5a3c') + R(16, 30, 218, 284, '#efe9d8');
  b += R(84, -14, 82, 40, C.steel) + R(98, -22, 54, 18, C.steel2);
  for (let i = 0; i < 7; i++) {
    const y = 66 + i * 34;
    b += R(34, y, 22, 22, 'none', `stroke="${C.ink}" stroke-width="3"`) + R(70, y + 7, i % 3 === 1 ? 110 : 140, 8, C.steel);
    if (i !== 5) b += L(`M37,${y + 11} L44,${y + 19} L58,${y - 4}`, C.red, 5);
  }
  // the hand that holds it
  b += P('M-60,236 L-6,226 L40,238 L52,262 L40,282 L-4,286 L-60,300Z', TONES[0].skin) + P('M-140,220 L-56,228 L-56,306 L-140,330Z', C.ink) + R(-70, 228, 16, 78, C.red);
  s += G('translate(470,300) rotate(-7)', b);
  return s;
};

const POSTERS = [
  { id: 'plate', n: 42, accent: 'red', head: [['CLEAN YOUR', 108], ['PLATE', 186]],
    small: ['Food is a gift from your Administrator;', 'don’t waste a crumb.'] },
  { id: 'smiling', n: 43, accent: 'cyan', head: [['KEEP', 172], ['SMILING', 120]],
    small: ['Complaints lower everyone’s output;', 'grumblers will be reassigned.'] },
  { id: 'counted', n: 44, accent: 'red', head: [['STAND UP AND', 90], ['BE COUNTED', 108]],
    small: ['The census keeps your rations coming;', 'only traitors hide from the count.'] },
];

Object.assign(res.DEFACE, {
  plate: { strike: [1], words: [["IT ISN'T", 384, 136, 112, -6, WHITE], ['EVEN FOOD', 384, 440, 132, -7, ORANGE]], lam: [660, 560, 0.9, 8] },
  smiling: { strike: [1], words: [['NOTHING TO', 384, 128, 96, -6, WHITE], ['SMILE ABOUT', 384, 506, 112, -7, ORANGE]], lam: [110, 580, 0.8, -8] },
  counted: { strike: [1], words: [['COUNT US', 384, 150, 120, -6, BLACK], ['OUT', 384, 470, 230, -8, ORANGE]], lam: [120, 590, 0.8, -8] },
});

// their own: WORK SLOW (a wrench in the works)
res.REBEL.rebel_slow = { paper: NEWS, art: () => {
  let s = `<g filter="url(#brush)">`;
  s += gear(330, 372, 210, 12, BLACK, NEWS) + gear(614, 568, 92, 8, BLACK, NEWS);
  // the wrench, dropped into the teeth
  s += G('translate(560,272) rotate(38)', [
    R(-24, -10, 48, 300, ORANGE),
    P('M-58,-96 L-22,-116 L-22,-58 L22,-58 L22,-116 L58,-96 L62,-30 L34,0 L-34,0 L-62,-30Z', ORANGE),
    `<circle cx="0" cy="262" r="15" fill="${NEWS}"/>`,
  ].join(''));
  // teeth knocked off, and the jolt
  s += P('M92,122 L134,108 L146,148 L106,162Z', BLACK) + P('M176,64 L210,76 L198,112 L164,100Z', BLACK) + P('M60,218 L92,210 L100,242 L68,250Z', BLACK);
  s += '</g>';
  s += L('M470,122 L500,68 M540,142 L592,100 M430,178 L372,152', ORANGE, 12, 'filter="url(#spray)"');
  s += stencil('WORK', 384, 808, 138, BLACK) + stencil('SLOW', 384, 956, 138, ORANGE) + stencil('SLOW', 384, 956, 138, ORANGE);
  s += typed('Drop a wrench. Lose a part. Take your time.', 384, 996, 24);
  return s; }, lam: [96, 650, 0.8, -8] };

module.exports = { ART, POSTERS };
