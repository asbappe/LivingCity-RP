// More posters, batch 6 (the owner, 5 December): moving, volunteer, reading for the Director's roll, and the
// Resistance's rebel_way. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, worker, officer, palm, TONES } = require('./lib.js');
const { walker } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad';

// KEEP MOVING: a line of citizens walks on under the arrow, a unit watching them pass
ART.moving = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(300, 110, 30, 1000, C.slate2, 0, 360);
  s += P('M30,62 L372,62 L372,22 L560,104 L372,186 L372,146 L30,146Z', C.cyan);
  s += R(0, 330, 720, 222, C.steel2) + R(0, 330, 720, 10, C.steel) + R(0, 552, 720, 68, C.ink);
  for (let i = 0; i < 5; i++) s += walker(8 + i * 112, 336, 0.84, {});
  s += officer(584, 116, 1.04, { lens: C.cyan, baton: true });
  return s;
};

// VOLUNTEER TODAY: one steps out of the line with a hand up
ART.volunteer = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(452, 236, 32, 1000, PALE, 0, 360);
  s += `<circle cx="452" cy="236" r="196" fill="${C.red}"/><circle cx="452" cy="236" r="196" fill="none" stroke="${C.redD}" stroke-width="10"/>`;
  s += worker(14, 262, 0.56, { tone: 3 }) + worker(98, 248, 0.62, { tone: 2 }) + worker(190, 232, 0.68, { tone: 1 });
  const t = TONES[0];
  // the raised arm, behind the body, and its open hand
  s += G('translate(318,142) scale(0.96)',
    P('M52,150 L98,142 L164,34 L130,18Z', t.b2) + P('M126,26 L160,42 L166,30 L132,14Z', t.bd) +
    G('translate(149,24) rotate(24) scale(0.4)', palm(-51, -190, 1, t.skin, 0)));
  s += worker(318, 142, 0.96, { tone: 0, smile: true });
  return s;
};

// APPROVED READING ONLY: a citizen hands old books in, into the city's bin
ART.reading = () => {
  const book = (x, y, w, h, rot, col) => G(`translate(${x},${y}) rotate(${rot})`,
    R(-w / 2, -h / 2, w, h, col) + R(-w / 2 + 8, -h / 2 + 6, w - 8, h - 12, C.paper) + R(-w / 2, -h / 2, w - 8, h, col) +
    R(-w / 2, -h / 2, 12, h, C.ink, 'opacity=".45"') + R(-w / 2 + 26, -h / 2 + 14, w - 52, 7, C.paper, 'opacity=".7"'));
  let s = R(0, 0, 720, 620, C.paper) + rays(520, 330, 32, 1000, PALE, 0, 360);
  // books already in the bin, and two on their way
  s += book(452, 306, 120, 84, -16, C.blueD) + book(566, 300, 112, 80, 22, '#6b5837') + book(512, 286, 96, 70, 4, C.steel);
  s += book(486, 92, 124, 88, -24, C.redD) + book(590, 184, 112, 80, 28, C.slate3);
  for (const [x, y] of [[430, 150], [454, 196], [640, 96], [654, 250]]) s += R(x, y, 8, 40, C.steel, 'opacity=".7"');
  s += P('M360,344 L680,344 L652,620 L388,620Z', C.slate) + P('M360,344 L680,344 L676,384 L364,384Z', C.slate2) + R(342, 322, 356, 30, C.ink);
  s += emblem(470, 424, 2.5, C.red);
  // the citizen, one more book in hand
  s += worker(26, 132, 0.92, { tone: 0, arm: 'out' });
  s += book(268, 286, 116, 82, 14, C.redD) + P('M214,282 L250,278 L254,300 L218,306Z', TONES[0].skin);
  return s;
};

const POSTERS = [
  { id: 'moving', n: 36, accent: 'cyan', head: [['KEEP', 170], ['MOVING', 118]],
    small: ['Loitering is an offence; if you have nowhere', 'to be, report to Labor Assignment.'] },
  { id: 'volunteer', n: 37, accent: 'red', head: [['VOLUNTEER', 108], ['TODAY', 170]],
    small: ['Extra shifts earn extra rations; your', 'Administrator remembers those who give more.'] },
  { id: 'reading', n: 38, accent: 'red', head: [['APPROVED', 134], ['READING ONLY', 90]],
    small: ['Old books are full of old lies;', 'hand them in at any Civil Protection post.'] },
];

Object.assign(res.DEFACE, {
  moving: { strike: [0], words: [['STAND YOUR', 372, 330, 100, -6, WHITE], ['GROUND', 384, 520, 150, -6, ORANGE]], lam: [64, 596, 0.8, -8] },
  volunteer: { strike: [1], words: [['NEVER', 384, 430, 210, -8, BLACK]], lam: [120, 130, 0.9, -8] },
  reading: { strike: [0], words: [['READ', 300, 270, 170, -7, BLACK], ['EVERYTHING', 384, 520, 104, -7, ORANGE]], lam: [676, 250, 0.9, 8] },
});

// their own: THERE IS A WAY OUT
res.REBEL.rebel_way = { paper: NEWS, art: () => {
  const arch = (k, extra) => { const cx = 384, cy = 520, X = v => (cx + (v - cx) * k).toFixed(1), Y = v => (cy + (v - cy) * k).toFixed(1);
    return `<path d="M${X(130)},${Y(700)} L${X(130)},${Y(360)} C${X(130)},${Y(110)} ${X(638)},${Y(110)} ${X(638)},${Y(360)} L${X(638)},${Y(700)}Z" ${extra}/>`; };
  let s = `<g filter="url(#brush)">`;
  s += arch(1, `fill="${BLACK}"`);
  for (const k of [0.76, 0.54, 0.36]) s += arch(k, `fill="none" stroke="${NEWS}" stroke-width="${(10 * k + 3).toFixed(1)}" opacity=".85"`);
  s += arch(0.2, `fill="${ORANGE}"`);
  // the way in, painted on the floor
  s += P('M330,694 L438,694 L412,618 L446,618 L384,566 L322,618 L356,618Z', ORANGE);
  s += R(96, 700, 576, 22, BLACK) + '</g>';
  s += stencil('THERE IS', 384, 826, 104, BLACK) + stencil('A WAY OUT', 384, 930, 104, ORANGE) + stencil('A WAY OUT', 384, 930, 104, ORANGE);
  s += typed('Follow the lambda.', 384, 988, 28);
  return s; }, lam: [668, 150, 1.0, 8] };

module.exports = { ART, POSTERS };
