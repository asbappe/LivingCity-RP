// More posters (the owner, 5 December): citadel, relocation, makeway for the Director's roll, and the
// Resistance's rebel_side. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, officer, citizen, reader } = require('./lib.js');
const { skyline, walker } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad';

// OUR CITADEL, OUR PRIDE: the spire out of the top of the picture, the low roofs, workers looking up
ART.citadel = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 90, 36, 1100, C.slate2, 0, 360);
  s += `<ellipse cx="360" cy="240" rx="270" ry="360" fill="${C.cyan}" opacity=".15"/>`;
  s += skyline(566, C.slate3, null, 7, 80);
  // the Citadel: two faces, its arms, the lit slits
  s += P('M214,590 L258,306 L246,296 L274,122 L290,-10 L364,-10 L372,590Z', C.ink);
  s += P('M364,-10 L436,-10 L452,152 L478,164 L470,332 L510,590 L372,590Z', C.night);
  s += P('M258,306 L176,330 L170,356 L254,344Z', C.ink) + P('M470,236 L560,216 L568,244 L474,270Z', C.night);
  s += P('M290,-10 L300,-10 L284,124 L268,300 L226,590 L214,590 L258,306 L246,296 L274,122Z', C.slate3);
  s += R(362, -10, 5, 600, C.slate2, 'opacity=".7"');
  for (const [x, y, h, o] of [[318, 50, 96, 1], [334, 210, 130, 0.8], [300, 400, 96, 0.9], [398, 110, 76, 0.9], [414, 300, 150, 1], [436, 470, 70, 0.7], [342, 470, 60, 0.7]])
    s += R(x, y, 6, h, C.cyan, `opacity="${o}"`);
  // the roofs at its foot, and the workers
  s += skyline(584, C.night2, C.warm, 48, 56) + R(0, 584, 720, 36, C.ink);
  s += reader(22, 468, 1.28, 0, true) + reader(150, 486, 1.14, 1, false) + reader(478, 488, 1.12, 2, true) + reader(596, 468, 1.28, 0, false);
  return s;
};

// RELOCATION IS A FRESH START: the train at the platform, a citizen with a case, a unit at the door
ART.relocation = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(360, 96, 36, 1000, PALE, 180, 360);
  // the carriage
  s += P('M-10,122 C-10,102 10,92 30,92 L690,92 C710,92 730,102 730,122 L730,476 L-10,476Z', C.steel);
  s += P('M-10,122 C-10,102 10,92 30,92 L690,92 C710,92 730,102 730,122 L730,136 L-10,136Z', C.ink);
  s += R(-10, 306, 740, 22, C.red) + R(-10, 440, 740, 36, C.slate2);
  for (const x of [28, 196, 548]) s += R(x, 160, 136, 124, C.ink) + R(x + 9, 169, 118, 106, C.warm) + R(x + 9, 169, 118, 30, C.paper, 'opacity=".5"');
  // its door, open
  s += R(366, 146, 128, 330, C.ink) + R(376, 156, 108, 320, C.night2) + P('M376,476 L484,476 L484,300 L376,372Z', C.warm, 'opacity=".22"') + R(494, 146, 18, 330, C.slate3);
  // the platform
  s += R(0, 476, 720, 144, C.slate) + R(0, 476, 720, 10, C.ink) + R(0, 502, 720, 7, C.paper, 'opacity=".75"');
  // the citizen and their case
  s += walker(232, 186, 1.14, { hat: C.blueD }) + G('translate(232,186) scale(1.14)',
    R(66, 124, 46, 36, C.paper) + R(66, 124, 46, 7, C.ink) + R(66, 138, 46, 4, C.steel) + `<path d="M80,124 L80,116 L98,116 L98,124" stroke="${C.ink}" stroke-width="3" fill="none"/>`);
  // the unit, an arm across the door
  s += G('translate(640,112) scale(-0.76,0.76)', officer(0, 0, 1, { point: true }));
  return s;
};

// MAKE WAY FOR CIVIL PROTECTION: units down the middle of the street, citizens flat against the walls
ART.makeway = () => {
  const VX = 360, VY = 300;
  // a wall's line at x, for the left wall (0 at the top edge, 1 at its foot)
  const wy = (x, u) => { const top = x * VY / VX, bot = 620 - x * (620 - VY) / VX; return top + (bot - top) * u; };
  const quad = (x1, x2, u1, u2, f, flip) => { const m = x => flip ? 720 - x : x;
    return P(`M${m(x1)},${wy(x1, u1).toFixed(1)} L${m(x2)},${wy(x2, u1).toFixed(1)} L${m(x2)},${wy(x2, u2).toFixed(1)} L${m(x1)},${wy(x1, u2).toFixed(1)}Z`, f); };
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 250, 36, 1000, C.slate2, 0, 360);
  s += `<ellipse cx="360" cy="270" rx="190" ry="270" fill="${C.cyan}" opacity=".2"/>`;
  // the street and its walls
  s += P('M232,414 L488,414 L720,620 L0,620Z', C.slate3);
  for (const flip of [false, true]) {
    s += quad(0, 232, 0, 1, C.steel, flip) + quad(0, 232, 0.86, 1, C.steel2, flip) + quad(222, 232, 0, 1, C.slate3, flip);
    for (const [x1, x2] of [[16, 66], [92, 136], [158, 194]]) s += quad(x1, x2, 0.1, 0.3, C.slate, flip) + quad(x1, x2, 0.4, 0.6, C.slate, flip);
  }
  // the citizens, backs to the walls
  s += citizen(175, 251, 0.81, { tone: 2 }) + citizen(105, 234, 1.11, { tone: 1, scarf: true }) + citizen(8, 204, 1.54, { tone: 0 });
  s += citizen(480, 251, 0.81, { tone: 3, scarf: true }) + citizen(526, 234, 1.11, { tone: 0 }) + citizen(589, 204, 1.54, { tone: 1 });
  // the units, coming on
  for (const [cx, k] of [[308, 0.5], [412, 0.5], [268, 0.7], [452, 0.7], [360, 0.95]]) {
    const feet = VY + k / 0.95 * 306;
    s += officer(cx - 60 * k, feet - 480 * k, k, { lens: C.cyan, baton: k > 0.9 });
  }
  return s;
};

const POSTERS = [
  { id: 'citadel', n: 48, accent: 'cyan', head: [['OUR CITADEL,', 90], ['OUR PRIDE', 120]],
    small: ['It’s the tallest building ever raised;', 'your work helped build it.'] },
  { id: 'relocation', n: 49, accent: 'red', head: [['RELOCATION', 108], ['IS A FRESH START', 67]],
    small: ['If your name is called, board the train;', 'your Administrator knows where you’re needed.'] },
  { id: 'makeway', n: 50, accent: 'cyan', head: [['MAKE WAY', 135], ['FOR CIVIL PROTECTION', 54]],
    small: ['Step aside when a unit passes;', 'they’re in a hurry to keep you safe.'] },
];

Object.assign(res.DEFACE, {
  citadel: { strike: [1], words: [['TEAR IT', 384, 290, 132, -8, WHITE], ['DOWN', 384, 460, 180, -8, ORANGE]], lam: [120, 130, 0.9, -8] },
  relocation: { strike: [1], words: [['NOBODY', 384, 108, 94, -4, BLACK, { tm: 3, jit: 4, run: 0.3 }], ['COMES BACK', 384, 592, 104, -5, ORANGE]], lam: [112, 430, 0.9, -8] },
  makeway: { strike: [0, 1], words: [['PUT THEM', 384, 290, 128, -7, WHITE], ['IN THE GROUND', 384, 452, 86, -7, ORANGE]], lam: [650, 110, 0.9, 8] },
});

// their own: WHICH SIDE ARE YOU ON?
res.REBEL.rebel_side = { paper: NEWS, art: () => {
  const k = 2.3, x = 576, y = 300;
  let s = `<g filter="url(#brush)">`;
  // their side: the mask
  s += G('translate(16,186) scale(3)',
    P('M6,150 L6,116 L28,104 L92,104 L114,116 L114,150Z', BLACK) + P('M32,92 L88,92 L94,108 L26,108Z', BLACK) +
    P('M30,8 L50,0 L70,0 L90,8 L98,34 L96,70 L84,94 L36,94 L24,70 L22,34Z', BLACK) +
    `<circle cx="44" cy="46" r="13" fill="${NEWS}"/><circle cx="76" cy="46" r="13" fill="${NEWS}"/>` + P('M30,8 L50,0 L46,24 L27,34 L22,34Z', NEWS, 'opacity=".5"') +
    P('M47,64 L73,64 L80,96 L40,96Z', NEWS) + `<circle cx="60" cy="81" r="10" fill="${BLACK}"/><circle cx="60" cy="81" r="4.5" fill="${NEWS}"/>`);
  // the line between
  s += `<path d="M384,84 L384,704" stroke="${BLACK}" stroke-width="9" stroke-dasharray="38 24" fill="none"/>`;
  // ours: the fist
  s += R(x - 24 * k, y + 30 * k, 48 * k, 690 - (y + 30 * k), ORANGE) + R(x - 40 * k, y - 44 * k, 80 * k, 86 * k, ORANGE) + R(x + 22 * k, y - 20 * k, 30 * k, 40 * k, ORANGE);
  s += [0, 1, 2].map(i => R(x - 22 * k + i * 20 * k, y - 44 * k, 4 * k, 34 * k, NEWS)).join('') + R(x - 24 * k, 600, 48 * k, 14, BLACK) + '</g>';
  const on = stencil('ARE YOU ON?', 384, 920, 104, ORANGE); // (twice over: orange is thin on this paper)
  s += stencil('WHICH SIDE', 384, 808, 104, BLACK) + on + on;
  s += typed('Sooner or later, everyone chooses.', 384, 986, 26);
  return s; }, lam: [576, 116, 0.9, 6] };

module.exports = { ART, POSTERS };
