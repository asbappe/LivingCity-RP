// More posters, batch 9 (the owner, 5 December): worker, weapon, walls for the Director's roll, and the
// Resistance's rebel_seven. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, worker, palm } = require('./lib.js');
const { E, rng, skyline } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad';

// WORKER OF THE WEEK: this week's portrait on the wall, and a frame still empty beside it
ART.worker = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(240, 350, 30, 1000, PALE, 0, 360) + R(0, 592, 720, 28, C.ink);
  // the portrait
  s += R(70, 132, 340, 436, C.ink) + R(84, 146, 312, 408, C.warm);
  s += `<clipPath id="wkframe"><rect x="94" y="156" width="292" height="388"/></clipPath><g clip-path="url(#wkframe)">`;
  s += R(94, 156, 292, 388, C.red) + rays(250, 330, 22, 600, C.redD, 0, 360) + worker(136, 206, 2.15, { smile: true }) + '</g>';
  // the rosette on its corner
  s += P('M372,530 L352,612 L378,598 L394,618 L404,534Z', C.redD) + P('M398,534 L412,616 L428,596 L452,606 L428,526Z', C.red);
  for (let i = 0; i < 12; i++) s += `<circle cx="${(400 + 46 * Math.cos(i * Math.PI / 6)).toFixed(1)}" cy="${(508 + 46 * Math.sin(i * Math.PI / 6)).toFixed(1)}" r="14" fill="${C.redD}"/>`;
  s += `<circle cx="400" cy="508" r="46" fill="${C.red}"/><circle cx="400" cy="508" r="29" fill="${C.warm}"/>`;
  s += P('M400,488 L405,501 L419,502 L408,511 L412,525 L400,517 L388,525 L392,511 L381,502 L395,501Z', C.red);
  // the empty one: it could be you
  s += R(486, 214, 184, 250, C.ink) + R(498, 226, 160, 226, C.warm) + R(506, 234, 144, 210, PALE);
  s += `<g fill="none" stroke="${C.steel}" stroke-width="5" stroke-dasharray="14 10" stroke-linecap="round"><circle cx="578" cy="310" r="36"/><path d="M518,444 C518,388 544,364 578,364 C612,364 638,388 638,444"/></g>`;
  s += R(528, 478, 100, 20, C.red);
  return s;
};

// FOUND A WEAPON?: a pistol on the cobbles in a chalk ring, a hand pulled back from it
ART.weapon = () => {
  const r = rng(46);
  let s = R(0, 0, 720, 620, C.ink);
  for (let row = 0; row < 12; row++) for (let col = -1; col < 10; col++) s += R(col * 84 + (row % 2) * 42 + 4, row * 54 + 4, 76, 46, r() < 0.3 ? C.slate2 : C.slate, 'rx="16"');
  s += E(330, 300, 250, 204, C.cyan, 'opacity=".2"') + E(340, 330, 190, 96, C.night, 'opacity=".5"');
  s += `<ellipse cx="330" cy="300" rx="236" ry="190" fill="none" stroke="#ece7d8" stroke-width="11" stroke-dasharray="120 9 60 7 200 12 90 8" stroke-linecap="round" filter="url(#rough)" opacity=".92"/>`;
  let gun = R(180, 262, 18, 24, C.steel) + P('M196,250 L470,250 L478,262 L478,300 L196,300Z', C.steel2) + R(300, 259, 72, 17, C.steel);
  for (let i = 0; i < 5; i++) gun += R(418 + i * 11, 256, 5, 38, C.steel);
  gun += R(204, 241, 12, 10, C.steel2) + R(454, 239, 16, 12, C.steel2) + P('M478,262 L496,252 L500,270 L478,284Z', C.steel);
  gun += P('M296,300 L478,300 L484,324 L296,324Z', C.steel) + P('M390,320 L482,320 L512,448 L430,454Z', C.steel) + P('M406,336 L470,336 L492,434 L438,438Z', C.slate3);
  gun += `<path d="M316,324 C316,376 394,376 398,324" fill="none" stroke="${C.steel}" stroke-width="11"/><path d="M368,324 L360,350" stroke="${C.steel}" stroke-width="8" stroke-linecap="round"/>`;
  s += G('rotate(-14 330 320)', gun);
  // the hand that nearly picked it up
  s += G('translate(505,474) rotate(-40) scale(1.15)', R(10, 200, 82, 260, C.blue) + R(8, 186, 86, 18, C.blueD)) + palm(505, 474, 1.15, C.paper, -40);
  return s;
};

// THE WALLS KEEP YOU SAFE: lit windows this side, eyes in the dark beyond
ART.walls = () => {
  const MON = '#1d3049', eye = (x, y, k) => `<circle cx="${x}" cy="${y}" r="${k}" fill="${C.red}"/><circle cx="${x + k * 4.6}" cy="${y - 2}" r="${k}" fill="${C.red}"/>`;
  let s = R(0, 0, 720, 620, C.night) + E(360, 262, 560, 170, C.night2);
  s += P('M-20,262 C0,160 60,100 126,92 C146,52 190,54 198,96 C250,112 282,180 292,262Z', MON) + eye(112, 142, 8);
  s += P('M236,262 C262,128 322,48 396,38 C418,-8 474,-4 478,42 C546,66 596,156 606,262Z', MON) + eye(382, 104, 11);
  s += P('M552,262 C566,188 606,140 648,134 C662,104 698,106 702,138 C732,160 742,206 746,262Z', MON) + eye(636, 180, 7);
  // the wall
  s += R(0, 250, 720, 370, C.slate2) + R(0, 250, 720, 14, C.steel) + R(0, 264, 720, 5, C.ink);
  for (let x = 0; x <= 720; x += 90) s += R(x - 3, 269, 6, 351, C.ink);
  for (let x = 45; x < 720; x += 90) s += R(x - 18, 292, 36, 8, C.cyan);
  for (const x of [150, 570]) s += P(`M${x - 40},620 L${x - 28},196 L${x - 10},172 L${x + 10},172 L${x + 28},196 L${x + 40},620Z`, C.slate3) + P(`M${x - 40},620 L${x - 28},196 L${x - 10},172 L${x - 4},172 L${x - 12},620Z`, C.steel) + R(x - 5, 206, 10, 64, C.cyan);
  s += emblem(322, 322, 1.9, C.slate3);
  // claws on its top, and no further
  for (const [x, k] of [[250, 1], [470, -1]]) s += P(`M${x},252 L${x - 8 * k},214 L${x + 10 * k},240 L${x + 14 * k},206 L${x + 24 * k},240 L${x + 34 * k},214 L${x + 38 * k},252Z`, MON);
  // home
  s += E(360, 620, 560, 150, C.warm, 'opacity=".12"') + skyline(622, C.ink, C.warm, 91, 130);
  return s;
};

const POSTERS = [
  { id: 'worker', n: 45, accent: 'red', head: [['WORKER', 176], ['OF THE WEEK', 98]],
    small: ['Work hard and it could be you;', 'your Administrator is watching.'] },
  { id: 'weapon', n: 46, accent: 'cyan', head: [['FOUND A', 150], ['WEAPON?', 150]],
    small: ['Leave it where it is and tell a unit;', 'only traitors carry arms.'] },
  { id: 'walls', n: 47, accent: 'cyan', dark: true, head: [['THE WALLS', 120], ['KEEP YOU SAFE', 83]],
    small: ['There’s nothing outside but monsters and traitors;', 'stay where She can protect you.'] },
];

Object.assign(res.DEFACE, {
  worker: { strike: [0], words: [['SLAVE', 384, 114, 122, -6, BLACK]], lam: [586, 546, 0.9, 8] },
  weapon: { words: [['KEEP IT.', 384, 124, 118, -7, WHITE], ['USE IT.', 384, 578, 128, -7, ORANGE]], lam: [640, 300, 0.9, 8] },
  walls: { strike: [1], words: [['THEY KEEP', 384, 380, 112, -7, WHITE], ['YOU IN', 384, 540, 140, -7, ORANGE]], lam: [650, 80, 0.9, 8] },
});

// their own: REMEMBER THE SEVEN HOURS (a clock, seven of its hours blacked out)
res.REBEL.rebel_seven = { paper: NEWS, art: () => {
  const cx = 384, cy = 372, pt = (a, r) => (cx + r * Math.sin(a * Math.PI / 180)).toFixed(1) + ',' + (cy - r * Math.cos(a * Math.PI / 180)).toFixed(1);
  let s = `<g filter="url(#brush)"><circle cx="${cx}" cy="${cy}" r="262" fill="none" stroke="${BLACK}" stroke-width="30"/>`;
  s += P(`M${cx},${cy} L${pt(0, 232)} A232,232 0 1 1 ${pt(210, 232)}Z`, BLACK);
  for (let h = 0; h < 12; h++) s += `<path d="M${pt(h * 30, 190)} L${pt(h * 30, 222)}" stroke="${h >= 1 && h <= 6 ? NEWS : BLACK}" stroke-width="${h % 3 === 0 ? 17 : 10}" stroke-linecap="round"/>`;
  s += `<path d="M${cx},${cy} L${pt(0, 208)}" stroke="${ORANGE}" stroke-width="20" stroke-linecap="round"/><path d="M${cx},${cy} L${pt(210, 150)}" stroke="${ORANGE}" stroke-width="28" stroke-linecap="round"/>`;
  s += `<circle cx="${cx}" cy="${cy}" r="24" fill="${ORANGE}"/></g>`;
  s += stencil('REMEMBER THE', 384, 792, 88, BLACK) + stencil('SEVEN HOURS', 384, 898, 100, ORANGE);
  s += typed('We lost in seven hours.', 384, 954, 26) + typed('We’ve had years to learn.', 384, 988, 26);
  return s; }, lam: [654, 116, 0.8, 8] };

module.exports = { ART, POSTERS };
