// More posters, batch 3 (the owner, 5 December): search, sleep, equipment for the Director's roll, and the
// Resistance's rebel_fear. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, head, officer, citizen, scanner, palm, TONES } = require('./lib.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, KRAFT, stencil, typed } = res;

const ART = {};
const PALE = '#cfc6ad';

// STOP WHEN TOLD: a unit points, a citizen has their hands up
ART.search = () => {
  const t = TONES[0];
  let s = R(0, 0, 720, 620, C.slate) + rays(486, 250, 30, 1000, C.slate2, 0, 360);
  s += `<ellipse cx="486" cy="320" rx="210" ry="300" fill="${C.cyan}" opacity=".14"/>` + R(0, 548, 720, 72, C.ink);
  s += G('translate(404,92) scale(2.0)',
    P('M12,66 L-8,-8 L8,-14 L30,58Z', t.b2) + P('M68,66 L88,-8 L72,-14 L50,58Z', t.b2) +
    P('M-12,-36 L8,-38 L10,-10 L-8,-6Z', t.skin) + P('M92,-36 L72,-38 L70,-10 L88,-6Z', t.skin));
  s += citizen(404, 92, 2.0, { tone: 0 });
  s += officer(56, 104, 1.08, { point: true, lens: C.cyan });
  return s;
};

// EARLY TO BED: the city asleep, a scanner at the window
ART.sleep = () => {
  let s = R(0, 0, 720, 620, C.night) + rays(566, 116, 30, 1000, C.night2, 0, 360);
  s += `<circle cx="566" cy="116" r="66" fill="${C.warm}"/><circle cx="592" cy="100" r="58" fill="${C.night}"/>`;
  for (const [x, y, r] of [[80, 60, 3], [170, 130, 2], [320, 50, 3], [420, 150, 2], [660, 230, 3], [470, 60, 2], [40, 210, 2]]) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="${C.paper}" opacity=".8"/>`;
  s += P('M236,190 L470,470 L20,470Z', C.cyan, 'opacity=".12"') + scanner(236, 168, 1.25, C.cyan);
  // the bed, and the citizen in it
  s += R(36, 310, 28, 270, C.ink) + R(656, 400, 28, 180, C.ink) + R(36, 476, 648, 62, C.slate3) + R(36, 538, 648, 16, C.ink);
  s += P('M74,430 C74,412 90,404 110,404 L236,404 C256,404 268,414 268,432 L268,476 L74,476Z', C.paper);
  s += G('translate(118,470) rotate(-90) scale(1.02)', head({ cap: null }));
  s += P('M232,476 C250,400 380,380 520,396 C600,404 660,424 684,452 L684,538 L232,538Z', C.blue) + P('M232,476 C250,400 380,380 520,396 C440,404 330,430 300,476Z', C.blue2);
  s += emblem(470, 440, 1.3, C.cyan) + R(0, 580, 720, 40, C.ink);
  return s;
};

// HANDS OFF CITY EQUIPMENT: a terminal, a hand, and no
ART.equipment = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(440, 270, 36, 1000, PALE, 0, 360);
  s += R(406, 430, 68, 190, C.ink) + P('M306,110 L574,110 L596,450 L284,450Z', C.ink) + P('M306,110 L574,110 L580,144 L300,144Z', C.slate2);
  s += R(330, 170, 220, 160, C.night) + R(338, 178, 204, 144, C.cyanD) + emblem(412, 206, 1.4, C.cyan) + R(356, 290, 168, 8, C.cyan, 'opacity=".75"');
  for (let i = 0; i < 6; i++) s += R(332 + i * 37, 356, 26, 18, C.steel) + R(332 + i * 37, 388, 26, 18, i === 5 ? C.red : C.steel);
  s += R(0, 266, 66, 112, C.blue) + R(54, 266, 14, 112, C.blueD) + palm(300, 254, 1.6, '#8f8a7c', 90);
  s += `<circle cx="206" cy="322" r="156" fill="none" stroke="${C.red}" stroke-width="28"/><path d="M96,212 L316,432" stroke="${C.red}" stroke-width="28"/>`;
  return s;
};

const POSTERS = [
  { id: 'search', n: 24, accent: 'cyan', head: [['STOP', 190], ['WHEN TOLD', 112]],
    small: ['Stand still and show your hands;', 'only traitors resist a search.'] },
  { id: 'sleep', n: 25, accent: 'cyan', dark: true, head: [['EARLY', 170], ['TO BED', 150]],
    small: ['A good citizen sleeps when the city sleeps;', 'only traitors stay awake.'] },
  { id: 'equipment', n: 26, accent: 'red', head: [['HANDS OFF', 116], ['CITY EQUIPMENT', 76]],
    small: ['Tampering is sabotage,', 'and sabotage is treason.'] },
];

Object.assign(res.DEFACE, {
  search: { strike: [1], words: [['RUN', 384, 400, 230, -8, WHITE]], lam: [650, 130, 0.9, 8] },
  sleep: { strike: [0], words: [['STAY', 384, 300, 150, -8, WHITE], ['AWAKE', 384, 450, 150, -8, ORANGE]], lam: [120, 560, 0.9, -8] },
  equipment: { strike: [0], words: [['CUT THE', 384, 112, 104, -5, BLACK], ['WIRES', 384, 400, 150, -7, ORANGE]], lam: [650, 560, 0.9, 8] },
});

// their own: THEY FEAR YOU
res.REBEL.rebel_fear = { paper: KRAFT, art: () => {
  const fist = (x, y, k, col) => R(x - 24 * k, y + 30 * k, 48 * k, 460, col) + R(x - 40 * k, y - 44 * k, 80 * k, 86 * k, col) + R(x + 22 * k, y - 20 * k, 30 * k, 40 * k, col) +
    [0, 1, 2].map(i => R(x - 22 * k + i * 20 * k, y - 44 * k, 4 * k, 34 * k, KRAFT)).join('');
  let s = `<g filter="url(#brush)">`;
  for (const [x, y, k] of [[110, 300, 0.9], [250, 220, 1.0], [520, 240, 1.0], [660, 310, 0.9], [180, 420, 0.8], [600, 430, 0.8]]) s += fist(x, y, k, BLACK);
  s += fist(384, 170, 1.25, ORANGE);
  // and one of them, small, under all of it
  s += R(0, 610, 768, 414, KRAFT) + P('M344,628 L364,618 L404,618 L424,628 L432,660 L428,694 L414,716 L354,716 L340,694 L336,660Z', BLACK);
  s += `<circle cx="366" cy="664" r="11" fill="${ORANGE}"/><circle cx="402" cy="664" r="11" fill="${ORANGE}"/>` + '</g>';
  s += stencil('THEY FEAR', 384, 812, 108, BLACK) + stencil('YOU', 384, 946, 128, ORANGE) + stencil('YOU', 384, 946, 128, ORANGE);
  s += typed('Count them. Then count us.', 384, 992, 26);
  return s; }, lam: [660, 760, 0.0, 0] };

module.exports = { ART, POSTERS };
