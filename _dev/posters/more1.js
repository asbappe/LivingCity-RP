// More of the Director of Propaganda's posters, and a Resistance paste-up (the owner, 5 December: "please also
// make more propaganda, more posters"). The words follow POSTER_BRIEF.md, "How the owner words them".
// Kinds: benefactors, rumours, enough (entities/lc_civposter.lua), and rebel_name. Drawn by gen.js.
const { C, P, R, G, rays, emblem, head, reader } = require('./lib.js');
const { skyline } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad';

// OUR BENEFACTORS PROVIDE: the Citadel over the city, and the city looking up at it
ART.benefactors = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(360, 430, 40, 1100, PALE, 180, 360);
  s += `<circle cx="360" cy="430" r="236" fill="${C.red}"/><circle cx="360" cy="430" r="204" fill="${C.redD}" opacity=".35"/>`;
  s += P('M328,0 L394,0 L424,610 L292,610Z', C.ink) + P('M328,0 L350,0 L338,610 L292,610Z', C.slate);
  s += P('M394,50 L452,116 L444,330 L404,296Z', C.slate) + P('M318,150 L270,204 L282,430 L310,396Z', C.slate2);
  s += P('M410,366 L474,424 L466,610 L418,610Z', C.slate2) + P('M304,440 L246,492 L250,610 L298,610Z', C.slate);
  for (let i = 0; i < 8; i++) s += R(352, 36 + i * 62, 26, 5, C.cyan, `opacity="${(0.9 - i * 0.06).toFixed(2)}"`);
  s += skyline(548, C.slate, C.warm, 12, 96) + R(0, 546, 720, 80, C.slate);
  s += reader(40, 492, 1.3, 0) + reader(176, 512, 1.2, 1, true) + reader(468, 508, 1.25, 2) + reader(596, 490, 1.35, 0, true);
  return s;
};

// RUMOURS ARE LIES: two neighbours with their heads together, and the city's own voice above them
ART.rumours = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 110, 30, 1000, C.slate2, 0, 180);
  s += R(352, 0, 16, 64, C.ink) + P('M306,64 L414,64 L470,150 L250,150Z', C.steel) + P('M306,64 L414,64 L430,90 L290,90Z', C.steel2) + R(244, 150, 232, 14, C.ink);
  for (let i = 0; i < 3; i++) s += `<path d="M${236 - i * 40},${186 + i * 30} Q360,${236 + i * 52} ${484 + i * 40},${186 + i * 30}" stroke="${C.cyan}" stroke-width="${9 - i * 2}" fill="none" opacity="${(0.9 - i * 0.25).toFixed(2)}" stroke-linecap="round"/>`;
  const one = (hair, b, b2) => P('M-30,170 L18,118 L72,118 L104,150 L112,260 L-36,260Z', b) + P('M18,118 L72,118 L104,150 L58,138Z', b2) + head({ hair });
  s += G('translate(36,268) scale(2.5)', one(C.ink, C.blue, C.blue2)) + G('translate(684,268) scale(-2.5,2.5)', one('#4a3526', '#335073', '#456a93'));
  // what passes between them: not allowed
  for (let i = 0; i < 3; i++) s += `<circle cx="${332 + i * 28}" cy="486" r="9" fill="${C.paper}"/>`;
  s += `<circle cx="360" cy="486" r="62" fill="none" stroke="${C.red}" stroke-width="15"/><path d="M316,442 L404,530" stroke="${C.red}" stroke-width="15" stroke-linecap="round"/>`;
  return s;
};

// YOUR RATION IS ENOUGH: one packet on a clean plate
ART.enough = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(360, 320, 36, 1000, PALE, 0, 360);
  s += R(0, 440, 720, 180, C.slate) + R(0, 440, 720, 8, C.ink);
  s += `<ellipse cx="360" cy="486" rx="270" ry="78" fill="${C.ink}" opacity=".3"/><ellipse cx="360" cy="470" rx="270" ry="78" fill="#efe9d8"/><ellipse cx="360" cy="468" rx="204" ry="54" fill="none" stroke="${C.steel2}" stroke-width="4"/>`;
  s += P('M266,120 L454,120 L468,462 L252,462Z', C.red) + P('M266,120 L454,120 L458,164 L262,164Z', C.redD) + P('M252,462 L468,462 L460,480 L260,480Z', C.redD);
  s += R(290, 206, 140, 150, C.paper) + emblem(332, 220, 1.4, C.red) + R(306, 296, 108, 9, C.ink) + R(306, 314, 108, 9, C.ink) + R(306, 332, 68, 9, C.ink);
  // a fork and a knife, set out as if for a feast
  s += R(92, 150, 9, 96, C.steel) + R(108, 150, 9, 96, C.steel) + R(124, 150, 9, 96, C.steel) + R(92, 236, 41, 16, C.steel) + R(105, 250, 15, 250, C.steel);
  s += P('M598,150 C626,170 630,300 624,340 L598,340Z', C.steel) + R(600, 340, 16, 160, C.steel);
  return s;
};

const POSTERS = [
  { id: 'benefactors', n: 21, accent: 'red', head: [['OUR BENEFACTORS', 72], ['PROVIDE', 150]],
    small: ['Food, work and a roof over your head;', 'what have the traitors ever given you?'] },
  { id: 'rumours', n: 22, accent: 'cyan', head: [['RUMOURS', 150], ['ARE LIES', 116]],
    small: ['If you didn’t hear it from the Administrator,', 'it isn’t true.'] },
  { id: 'enough', n: 23, accent: 'red', head: [['YOUR RATION', 98], ['IS ENOUGH', 118]],
    small: ['It has everything a citizen needs;', 'only traitors ask for more.'] },
];

// what the Resistance paints over them
Object.assign(res.DEFACE, {
  benefactors: { strike: [1], words: [['NO MASTERS', 384, 430, 104, -6, WHITE], ['NO BENEFACTORS', 384, 548, 80, -6, ORANGE]], lam: [120, 130, 0.9, -8] },
  rumours: { words: [['SHE', 384, 330, 150, -8, WHITE], ['LIES', 384, 480, 170, -8, ORANGE]], lam: [650, 560, 0.9, 8] },
  enough: { strike: [1], words: [['WE ARE', 384, 300, 120, -7, BLACK], ['HUNGRY', 384, 580, 140, -5, WHITE]], lam: [130, 140, 0.9, 8] },
});

// their own paste-up: YOU HAVE A NAME
res.REBEL.rebel_name = { paper: NEWS, art: () => {
  let s = `<g filter="url(#brush)">`;
  s += `<ellipse cx="384" cy="290" rx="150" ry="182" fill="${BLACK}"/>` + P('M140,720 C160,548 286,500 384,500 C482,500 608,548 628,720Z', BLACK);
  s += R(206, 226, 356, 104, NEWS);
  let x = 222;
  for (const w of [10, 4, 16, 6, 4, 12, 8, 4, 18, 6, 10, 4, 14, 6, 8]) { s += R(x, 238, w, 80, BLACK); x += w + 8; }
  s += '</g>';
  s += `<path d="M176,356 L596,206" stroke="${ORANGE}" stroke-width="36" stroke-linecap="round" filter="url(#brush)"/>`;
  s += stencil('YOU HAVE', 384, 826, 116, BLACK) + stencil('A NAME', 384, 930, 120, ORANGE);
  s += typed('They gave you a number.', 384, 966, 24) + typed('Don’t answer to it.', 384, 994, 24);
  return s; }, lam: [650, 120, 0.8, 8] };

module.exports = { ART, POSTERS };
