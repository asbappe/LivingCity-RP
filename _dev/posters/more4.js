// More posters, batch 5 (the owner, 5 December): listen, strangers, canals for the Director's roll, and the
// Resistance's rebel_vort. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, reader, adminBust } = require('./lib.js');
const { L, walker } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};

// WHEN SHE SPEAKS, LISTEN: her face on the city's screen, every head turned up to it
ART.listen = () => {
  let s = R(0, 0, 720, 620, C.night) + rays(360, 220, 40, 1000, C.night2, 0, 360);
  s += P('M132,416 L588,416 L720,620 L0,620Z', C.cyan, 'opacity=".26"') + R(0, 500, 720, 120, C.cyanD, 'opacity=".35"');
  // the screen, hung from above
  s += R(236, 0, 14, 30, C.steel) + R(470, 0, 14, 30, C.steel);
  s += R(120, 22, 480, 398, C.ink) + R(130, 32, 460, 378, C.steel) + R(142, 44, 436, 354, C.cyanD);
  s += `<clipPath id="m4scr"><rect x="142" y="44" width="436" height="354"/></clipPath><g clip-path="url(#m4scr)">`;
  s += rays(360, 200, 30, 600, C.cyan, 0, 360, 'opacity=".25"') + G('translate(207,56) scale(1.8)', adminBust());
  s += R(142, 44, 436, 354, C.cyan, 'opacity=".16"');
  for (let y = 48; y < 398; y += 9) s += R(142, y, 436, 2, C.ink, 'opacity=".2"');
  s += '</g>' + emblem(346, 400, 0.4, C.cyan);
  // her voice, either side
  s += L('M92,150 C66,190 66,250 92,290', C.cyan, 10, 'opacity=".85"') + L('M56,116 C12,180 12,260 56,324', C.cyan, 10, 'opacity=".45"');
  s += L('M628,150 C654,190 654,250 628,290', C.cyan, 10, 'opacity=".85"') + L('M664,116 C708,180 708,260 664,324', C.cyan, 10, 'opacity=".45"');
  // the street under it: everyone has stopped
  for (let i = 0; i < 8; i++) s += reader(-14 + i * 94, 446, 1.15, [2, 3, 1, 3, 2, 1, 3, 2][i], i % 3 === 1);
  for (let i = 0; i < 5; i++) s += reader(-46 + i * 150, 496, 1.7, i % 2, i % 2 === 0);
  return s;
};

// DON'T TALK TO STRANGERS: someone in a doorway beckons; the citizen walks on under the lamp
ART.strangers = () => {
  let s = R(0, 0, 720, 620, C.slate3);
  for (let r = 0; r < 14; r++) {
    s += R(0, r * 40, 720, 3, C.slate2);
    for (let c = 0; c < 8; c++) s += R(c * 100 + (r % 2 ? 50 : 0), r * 40, 3, 40, C.slate2);
  }
  // the lamp, its light, the pavement
  s += P('M572,84 L636,84 L716,548 L400,548Z', C.paper);
  s += R(598, 0, 12, 66, C.ink) + P('M574,62 L634,62 L646,86 L562,86Z', C.ink) + R(580, 86, 48, 8, C.warm);
  s += R(0, 548, 720, 72, C.ink) + P('M400,548 L716,548 L720,620 L384,620Z', C.steel);
  // the doorway, lit red from inside, and the one who waits in it
  s += R(44, 108, 252, 440, C.ink) + R(60, 124, 220, 424, C.redD) + P('M60,124 L280,124 L280,548 L230,548 L200,300Z', C.red, 'opacity=".35"');
  s += P('M92,548 L102,352 L140,318 L200,318 L238,352 L246,548Z', C.ink);
  s += P('M144,248 L196,248 L192,298 L170,312 L148,298Z', C.ink) + P('M136,238 L140,188 L200,188 L204,238Z', C.ink) + R(112, 236, 116, 12, C.ink);
  s += R(151, 264, 13, 5, C.paper) + R(177, 264, 13, 5, C.paper);
  // the arm out of the door, one finger crooked
  s += P('M220,342 L344,314 L350,346 L228,386Z', C.ink) + P('M338,304 L374,300 L380,340 L344,350Z', C.ink);
  s += L('M364,306 L371,270 C373,252 350,250 350,268 L351,282', C.ink, 13);
  // the citizen, eyes ahead
  s += `<ellipse cx="578" cy="552" rx="104" ry="12" fill="${C.ink}" opacity=".35"/>` + walker(486, 96, 1.75);
  return s;
};

// STAY OUT OF THE CANALS: the tunnel's mouth, black water, a barrier across it
ART.canals = () => {
  let s = R(0, 0, 720, 620, C.slate2);
  // the railing above, the wall
  s += R(0, 26, 720, 6, C.ink) + R(0, 56, 720, 12, C.ink);
  for (let x = 20; x < 720; x += 68) s += R(x, 26, 6, 34, C.ink);
  s += R(0, 68, 720, 380, C.slate3) + R(0, 68, 720, 18, C.steel);
  for (const x of [90, 630]) s += R(x, 86, 4, 362, C.slate2);
  s += R(0, 250, 150, 4, C.slate2) + R(570, 250, 150, 4, C.slate2);
  // the tunnel
  s += P('M172,448 L172,262 C172,88 548,88 548,262 L548,448Z', C.steel) + P('M196,448 L196,262 C196,116 524,116 524,262 L524,448Z', C.night);
  s += P('M240,448 L240,286 C240,176 480,176 480,286 L480,448Z', '#070b11');
  s += R(346, 92, 28, 16, C.ink) + P('M360,108 L470,448 L250,448Z', C.cyan, 'opacity=".10"');
  // the water
  s += R(0, 448, 720, 172, C.night2) + P('M196,448 L524,448 L566,620 L154,620Z', C.night);
  s += P('M0,448 L100,448 L44,620 L0,620Z', C.slate) + P('M720,448 L620,448 L676,620 L720,620Z', C.slate);
  for (const [x, y, w] of [[130, 520, 70], [250, 548, 110], [430, 528, 90], [540, 574, 80], [300, 596, 130], [120, 590, 60], [470, 492, 60]]) s += R(x, y, w, 4, C.cyan, 'opacity=".32"');
  // the barrier: striped, bolted across
  s += R(146, 366, 22, 140, C.ink) + R(552, 366, 22, 140, C.ink);
  s += `<clipPath id="m4bar"><rect x="134" y="386" width="452" height="48"/></clipPath><g clip-path="url(#m4bar)">` + R(134, 386, 452, 48, C.warm);
  for (let i = 0; i < 10; i++) s += P(`M${140 + i * 52},386 L${166 + i * 52},386 L${144 + i * 52},434 L${118 + i * 52},434Z`, C.ink);
  s += '</g>' + R(134, 384, 452, 5, C.ink) + R(134, 431, 452, 5, C.ink);
  // a warning, and whose wall it is
  s += P('M634,144 L698,254 L570,254Z', C.ink) + P('M634,166 L680,244 L588,244Z', C.warm) + R(628, 188, 12, 32, C.ink) + `<circle cx="634" cy="232" r="7" fill="${C.ink}"/>`;
  s += R(36, 136, 104, 126, C.ink) + R(43, 143, 90, 112, C.slate) + emblem(62, 158, 1.3, C.cyan) + R(58, 232, 60, 6, C.cyan, 'opacity=".75"');
  return s;
};

const POSTERS = [
  { id: 'listen', n: 30, accent: 'cyan', dark: true, head: [['WHEN SHE SPEAKS,', 70], ['LISTEN', 160]],
    small: ['Stop what you’re doing and face the nearest screen;', 'she only wants what’s best for you.'] },
  { id: 'strangers', n: 31, accent: 'red', head: [['DON’T TALK', 108], ['TO STRANGERS', 90]],
    small: ['If you don’t know them, Civil Protection should;', 'report unfamiliar faces.'] },
  { id: 'canals', n: 32, accent: 'cyan', head: [['STAY OUT OF', 98], ['THE CANALS', 108]],
    small: ['The canals are unsafe and off limits;', 'trespassers will be treated as traitors.'] },
];

Object.assign(res.DEFACE, {
  listen: { strike: [1], words: [['STOP', 384, 280, 200, -7, ORANGE], ['LISTENING', 384, 552, 116, -6, WHITE]], lam: [660, 96, 0.8, 8] },
  strangers: { strike: [0], words: [['TALK', 280, 270, 190, -8, WHITE], ['TO US', 280, 452, 140, -8, ORANGE]], lam: [650, 580, 0.9, 8] },
  canals: { strike: [0], words: [['THIS WAY', 384, 250, 118, -7, WHITE], ['OUT', 384, 440, 210, -7, ORANGE]], lam: [110, 560, 0.9, -8] },
});

// their own: FREE THE VORTIGAUNTS
res.REBEL.rebel_vort = { paper: NEWS, art: () => {
  // (the owner, 5 December: the first one, a round head seen from the front on a man's shoulders, "doesn't
  // look like a vort at all"; of this one: "isn't too bad ... just needs to be a bit skinnier in the torso".
  // The whole creature from the side: the head carried low and forward of a humped back, the great eye and
  // three small ones, the small arm on the chest, two-fingered claws, legs that bend backward at the hock.
  // Both arms up, the chain between its cuffs snapped; the collar still on its neck.)
  const st = (d, w, col) => `<path d="${d}" stroke="${col || BLACK}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
  const link = (x, y, a) => `<ellipse cx="${x}" cy="${y}" rx="15" ry="9" transform="rotate(${a} ${x} ${y})" fill="none" stroke="${ORANGE}" stroke-width="7"/>`;
  const claws = (x, y, pts) => `<path d="${pts.map(([cx, cy, ex, ey]) => `M${x},${y} Q${cx},${cy} ${ex},${ey}`).join(' ')}" stroke="${BLACK}" stroke-width="13" fill="none" stroke-linecap="round"/>`;
  let s = `<g filter="url(#brush)">`;
  // the far arm and the far leg, behind the body
  s += st('M422,274 L402,168', 30) + st('M402,168 L346,94', 24) + claws(346, 94, [[316, 84, 292, 58], [330, 62, 316, 34], [352, 70, 362, 50]]);
  const leg = P('M440,462 L516,494 L428,604 L366,566Z', BLACK) + P('M374,568 L420,552 L488,638 L452,664Z', BLACK) + P('M448,642 L490,652 L450,724 L412,712Z', BLACK) + P('M444,700 L360,722 L448,728Z', BLACK);
  s += G('translate(44,-6)', leg);
  // the body, leaning forward: the hump of the back high behind the head, a lean chest, a narrow waist
  s += P('M358,300 C350,348 364,398 398,438 L444,498 L512,494 C524,430 508,340 474,284 C450,250 406,232 370,254Z', BLACK);
  // the thick neck, down and forward to the head: a domed skull, a blunt face, a short jaw
  s += P('M372,246 L358,336 L292,356 L286,286Z', BLACK);
  s += P('M332,266 C324,238 288,226 250,230 C210,234 176,254 160,284 C150,304 148,330 156,350 C162,366 176,376 196,378 L262,380 C286,378 302,364 308,346 L332,318Z', BLACK);
  // the near leg: a heavy thigh, then it bends backward at the hock and stands on two toes
  s += leg;
  // the near arm, raised
  s += st('M394,290 L340,182', 31) + st('M340,182 L264,106', 26) + claws(264, 106, [[232, 100, 204, 74], [244, 74, 226, 46], [268, 80, 276, 58]]);
  // the small arm on its chest
  s += st('M366,408 L318,432 L302,464', 14) + st('M302,464 L286,474 M302,464 L306,482', 7);
  // its eyes: the great one, and three small above it
  s += `<circle cx="190" cy="312" r="21" fill="${ORANGE}"/><circle cx="184" cy="314" r="9" fill="${BLACK}"/><circle cx="180" cy="310" r="3.5" fill="${NEWS}"/>`;
  for (const [x, y, r] of [[212, 270, 6], [238, 260, 7], [264, 266, 6]]) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${ORANGE}"/>`;
  s += st('M160,352 L170,360 L178,352 L188,363 L197,355 L207,366 L216,359', 4, NEWS);
  // the collar still on its neck, a snapped length of chain hanging from it
  s += st('M352,254 L340,340', 22, ORANGE) + link(336, 360, 80) + link(332, 382, 100) + `<path d="M326,398 C312,402 312,420 324,424" stroke="${ORANGE}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  // the cuffs, and what is left of the chain that held them together
  s += st('M286,128 L272,114', 34, ORANGE) + st('M364,118 L352,102', 32, ORANGE);
  s += link(262, 140, 85) + link(260, 164, 100) + `<path d="M258,180 C246,186 248,202 260,204" stroke="${ORANGE}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  s += link(352, 136, 80) + `<path d="M354,152 C366,158 366,174 354,176" stroke="${ORANGE}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  // (a black bar for the word that matters)
  s += R(40, 850, 688, 92, BLACK) + '</g>';
  s += stencil('FREE THE', 384, 826, 112, BLACK) + stencil('VORTIGAUNTS', 384, 930, 96, ORANGE);
  s += typed('They are not our enemy.', 384, 968, 24) + typed('They never were.', 384, 996, 24);
  return s; }, lam: [668, 130, 0.8, 8] };

module.exports = { ART, POSTERS };
