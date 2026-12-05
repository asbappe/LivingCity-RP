// More posters, batch 5 (the owner, 5 December): inspect, uniform, credits for the Director's roll, and the
// Resistance's rebel_dream. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem } = require('./lib.js');
const { E, L, T } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const GLOVE = '#141c26', WALL = '#40556c';

// INSPECTIONS ARE ROUTINE: a unit's fist on a flat's door, the light still on behind it
ART.inspect = () => {
  let s = R(0, 0, 720, 620, C.slate3) + rays(372, 250, 30, 1000, WALL, 0, 360);
  s += R(0, 548, 720, 72, C.ink);
  // the door, its number, its peephole
  s += R(372, 34, 300, 514, C.ink) + R(388, 50, 268, 498, C.slate);
  s += R(412, 76, 220, 190, C.slate2) + R(412, 300, 220, 216, C.slate2);
  s += R(482, 104, 80, 50, C.paper) + T(522, 143, '27', 40, C.ink);
  s += `<circle cx="522" cy="200" r="11" fill="${C.ink}"/><circle cx="522" cy="200" r="5" fill="${C.warm}"/>`;
  s += R(612, 284, 16, 60, C.steel2) + `<circle cx="620" cy="300" r="15" fill="${C.steel}"/>`;
  // the light under it
  s += R(388, 536, 268, 12, C.warm) + P('M388,548 L656,548 L720,620 L300,620Z', C.warm, 'opacity=".5"');
  // the arm and the glove
  let a = P('M0,176 L226,204 L226,300 L0,330Z', GLOVE) + P('M0,176 L226,204 L226,222 L0,198Z', C.slate);
  a += P('M84,187 L128,192 L128,313 L84,319Z', C.red);
  a += R(214, 198, 18, 108, C.steel);
  a += P('M232,202 L318,192 L356,206 L368,230 L368,276 L352,300 L232,302Z', C.ink);
  a += P('M232,202 L318,192 L356,206 L330,214 L232,220Z', C.slate2);
  for (let i = 0; i < 3; i++) a += R(326, 228 + i * 24, 40, 4, C.slate2);
  a += P('M250,288 L318,280 L334,300 L320,320 L258,316Z', C.ink) + P('M258,316 L320,320 L318,326 L260,322Z', C.slate2);
  s += G('translate(-96,-66) scale(1.26)', a);
  // the knock
  for (const d of ['M348,150 L332,108', 'M374,160 L386,116', 'M398,180 L432,150', 'M348,350 L332,392', 'M376,340 L392,382'])
    s += L(d, C.warm, 10);
  return s;
};

// MAKE DO AND MEND: a citizen's jacket, a needle, a thread
ART.uniform = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(330, 300, 32, 1000, C.slate2, 0, 360);
  s += E(330, 330, 300, 330, C.cyan, 'opacity=".12"');
  // the jacket
  s += P('M196,130 L96,196 L52,512 L140,528 L204,300Z', C.blueD) + P('M464,130 L564,196 L608,512 L520,528 L456,300Z', C.blueD);
  s += P('M196,130 L270,96 L390,96 L464,130 L490,620 L170,620Z', C.blue);
  s += P('M196,130 L270,96 L300,124 L214,160Z', C.blue2) + P('M464,130 L390,96 L360,124 L446,160Z', C.blue2);
  s += P('M286,84 L374,84 L330,152Z', C.ink);
  s += P('M270,96 L286,84 L330,152 L302,176 L256,122Z', C.blue2) + P('M390,96 L374,84 L330,152 L358,176 L404,122Z', C.blue2);
  s += R(323, 166, 14, 454, C.blueD);
  for (let i = 0; i < 5; i++) s += `<circle cx="330" cy="${206 + i * 86}" r="7" fill="${C.paper}"/>`;
  s += R(214, 236, 84, 78, C.blue2) + P('M214,236 L298,236 L298,254 L256,266 L214,254Z', C.blueD);
  s += R(52, 500, 90, 14, C.blue2, 'transform="rotate(10 96 507)"') + R(518, 500, 90, 14, C.blue2, 'transform="rotate(-10 563 507)"');
  // a patch already sewn on, and the tear being closed
  s += `<rect x="372" y="388" width="84" height="76" fill="${C.blue2}" stroke="${C.paper}" stroke-width="4" stroke-dasharray="11 8" transform="rotate(-6 414 426)"/>`;
  s += P('M366,206 L392,226 L376,246 L404,266 L388,290 L414,308 L404,318 L378,300 L392,274 L364,256 L380,232 L358,216Z', C.ink);
  for (let i = 0; i < 3; i++) s += L(`M${368 + i * 6},${268 + i * 16} L${398 + i * 6},${252 + i * 16} M${372 + i * 6},${252 + i * 16} L${394 + i * 6},${268 + i * 16}`, C.paper, 5);
  // the needle and its thread
  s += L('M392,242 C470,300 620,330 664,250 C700,180 640,120 596,96', C.paper, 5);
  s += P('M376,222 L384,214 L604,74 L612,86 L392,226Z', C.steel2) + P('M376,222 L384,214 L604,74 L608,80Z', '#e8ecec');
  s += E(596, 84, 9, 4, C.slate, 'transform="rotate(-32 596 84)"');
  // the spool
  s += R(566, 450, 96, 16, C.steel2) + R(578, 466, 72, 98, C.paper) + R(566, 564, 96, 16, C.steel2);
  for (let i = 0; i < 6; i++) s += R(578, 474 + i * 15, 72, 3, C.steel);
  s += L('M650,470 C700,430 690,330 660,262', C.paper, 5);
  return s;
};

// CREDITS ARE EARNED: the city's hand above, the worker's hand below, the factory behind
ART.credits = () => {
  let s = R(0, 0, 720, 620, C.red) + rays(400, 280, 32, 1000, C.redD, 0, 360);
  // the factory
  s += R(0, 540, 720, 80, C.ink);
  s += P('M392,540 L392,468 L448,430 L448,468 L504,430 L504,468 L560,430 L560,540Z', C.ink);
  s += R(590, 330, 36, 210, C.ink) + R(646, 380, 30, 160, C.ink) + R(584, 322, 48, 12, C.ink) + R(641, 372, 40, 12, C.ink);
  s += E(630, 286, 34, 26, C.redD) + E(668, 250, 44, 32, C.redD) + E(700, 206, 40, 30, C.redD);
  for (let i = 0; i < 4; i++) s += R(410 + i * 38, 492, 20, 26, C.warm);
  // the hand that gives
  s += P('M470,0 L660,0 L590,160 L462,124Z', GLOVE) + P('M470,0 L512,0 L484,130 L462,124Z', C.slate2);
  s += P('M474,84 L612,122 L602,148 L466,110Z', C.steel);
  s += P('M462,124 L590,160 L570,236 L538,262 L506,250 L500,212 L470,236 L440,222 L444,170Z', GLOVE);
  s += P('M470,236 L500,212 L506,250 L490,262Z', C.slate2);
  // the credits, falling
  const coin = (x, y, r, rot) => G(`translate(${x},${y}) rotate(${rot})`,
    `<circle r="${r}" fill="${C.ink}"/><circle r="${r - 6}" fill="${C.warm}"/>` + emblem(-r * 0.4, -r * 0.46, r / 50, C.ink));
  s += coin(488, 316, 40, -12) + coin(438, 250, 30, 14);
  // the hand that earned them
  s += P('M0,520 L128,436 L262,572 L190,620 L0,620Z', C.blue) + P('M128,436 L150,422 L286,560 L262,572Z', C.blueD);
  s += P('M150,452 L196,412 L318,400 L600,392 L624,408 L600,426 L440,436 L350,472 L262,548Z', C.paper);
  s += P('M262,548 L350,472 L440,436 L600,426 L624,408 L628,418 L604,440 L446,452 L362,490 L276,562Z', C.steel);
  s += P('M300,404 L346,340 L376,348 L364,402Z', C.paper) + P('M346,340 L376,348 L372,362 L350,356Z', C.steel2);
  s += coin(452, 372, 36, 6);
  s += P('M404,398 L600,392 L624,408 L600,426 L440,436 L404,430Z', C.paper);
  for (let i = 0; i < 3; i++) s += R(446 + i * 46, 396, 3, 34, C.steel);
  return s;
};

const POSTERS = [
  { id: 'inspect', n: 33, accent: 'red', head: [['INSPECTIONS', 96], ['ARE ROUTINE', 96]],
    small: ['Open your door when a unit knocks;', 'only traitors keep them waiting.'] },
  { id: 'uniform', n: 34, accent: 'cyan', head: [['MAKE DO', 140], ['AND MEND', 124]],
    small: ['Your uniform is city property;', 'keep it clean and wear it with pride.'] },
  { id: 'credits', n: 35, accent: 'red', head: [['CREDITS', 144], ['ARE EARNED', 104]],
    small: ['An honest shift is the only way;', 'thieves and traitors lose everything.'] },
];

Object.assign(res.DEFACE, {
  inspect: { strike: [1], words: [['BOLT', 384, 280, 190, -8, WHITE], ['THE DOOR', 384, 440, 120, -8, ORANGE]], lam: [120, 110, 0.9, -8] },
  uniform: { strike: [0], words: [['PRISON', 384, 300, 150, -8, WHITE], ['BLUES', 384, 460, 170, -8, ORANGE]], lam: [120, 130, 0.9, -8] },
  credits: { strike: [1], words: [['STEAL IT', 384, 250, 130, -7, WHITE], ['BACK', 384, 420, 200, -7, BLACK]], lam: [130, 150, 0.9, -8] },
});

// their own: DON'T DREAM THEIR DREAMS (a sleeper, and what the city has put in the dream)
res.REBEL.rebel_dream = { paper: NEWS, art: () => {
  let s = `<g filter="url(#brush)">`;
  for (const [x, y, r] of [[384, 216, 150], [262, 256, 108], [508, 256, 112], [330, 152, 100], [448, 148, 104], [384, 312, 118]]) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${BLACK}"/>`;
  s += `<circle cx="298" cy="442" r="27" fill="${BLACK}"/><circle cx="266" cy="490" r="15" fill="${BLACK}"/>`;
  s += emblem(296, 118, 4.4, ORANGE);
  // the sleeper: a pillow, a head, a blanket
  s += `<rect x="92" y="644" width="320" height="92" rx="40" fill="${BLACK}"/><rect x="103" y="654" width="298" height="72" rx="31" fill="${WHITE}"/>`;
  s += G('translate(130,722) rotate(-90) scale(2)', P('M30,122 L30,92 L22,74 L20,48 L28,24 L46,10 L66,10 L82,22 L86,40 L86,48 L97,64 L89,68 L91,76 L87,80 L88,90 L80,100 L62,98 L58,122Z', BLACK));
  s += P('M366,606 C450,580 590,592 704,644 L704,736 L366,736Z', BLACK);
  s += `<path d="M242,582 L242,560" stroke="${NEWS}" stroke-width="6" stroke-linecap="round"/>` + '</g>';
  const their = stencil('THEIR DREAMS', 384, 924, 94, ORANGE);
  s += stencil("DON'T DREAM", 384, 826, 98, BLACK) + their + their;
  s += typed('They’re in your sleep now. Wake up.', 384, 982, 26);
  return s; }, lam: [662, 120, 0.8, 8] };

module.exports = { ART, POSTERS };
