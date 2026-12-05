// More posters (the owner, 5 December, picked from the list written but not drawn): journey and model for
// the Director's roll, with the owner's own paint-overs (ESCAPE THE CITY, BE FREE), and the Resistance's
// rebel_mother and rebel_alone (its small words the owner's: "Follow the lambdas"). Drawn by gen.js.
const { C, P, R, G, rays, emblem, officer, citizen, reader } = require('./lib.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed, lambda } = res;

const ART = {};
const PALE = '#cfc6ad';
const RED = '#b3261c';

// a checkpoint's bar: striped, w long, from 0,0 along x
const bar = w => { let s = R(0, -15, w, 30, C.paper);
  for (let x = 20; x + 30 < w; x += 60) s += P(`M${x + 18},-15 L${x + 48},-15 L${x + 30},15 L${x},15Z`, C.red);
  return s + R(0, -15, w, 4, C.ink); };

// IS YOUR JOURNEY NECESSARY?: the bar down across the street, a unit behind it, the queue's heads in front
ART.journey = () => {
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 210, 30, 1000, C.slate2, 0, 360);
  s += `<ellipse cx="360" cy="300" rx="200" ry="260" fill="${C.cyan}" opacity=".16"/>`;
  // the gate: two piers and a beam, the city's mark on it
  s += R(0, 70, 720, 62, C.slate3) + R(0, 132, 720, 6, C.ink) + R(24, 138, 100, 400, C.slate3) + R(596, 138, 100, 400, C.slate3) + R(112, 138, 12, 400, C.ink) + R(596, 138, 12, 400, C.ink);
  s += emblem(338, 78, 1.0, C.cyan);
  s += R(0, 520, 720, 100, C.slate3) + R(0, 520, 720, 6, C.steel);
  // the unit behind the bar
  s += officer(306, 128, 0.88, { lens: C.cyan, baton: true });
  // the bar, down, on its post
  s += R(84, 368, 36, 166, C.ink) + R(93, 352, 18, 24, C.red) + G('translate(102,406)', bar(548)) + R(636, 386, 14, 148, C.ink);
  // the queue, seen from behind
  s += reader(30, 452, 1.5, 0) + reader(190, 470, 1.45, 2, true) + reader(424, 458, 1.5, 1) + reader(578, 476, 1.4, 3, true);
  return s;
};

// BE A MODEL CITIZEN: the bar raised for them, a unit standing by, a rosette on the chest
ART.model = () => {
  let s = R(0, 0, 720, 620, C.paper) + rays(360, 262, 32, 1000, PALE, 0, 360);
  s += `<circle cx="360" cy="262" r="226" fill="${C.red}"/><circle cx="360" cy="262" r="226" fill="none" stroke="${C.redD}" stroke-width="10"/>`;
  s += R(0, 548, 720, 72, C.slate) + R(0, 548, 720, 6, C.ink);
  // the bar, up
  s += G('translate(634,404) rotate(-74)', bar(360)) + R(614, 384, 38, 170, C.ink) + R(624, 368, 18, 24, C.red);
  // the unit, standing by
  s += officer(34, 124, 0.9, { lens: C.paper });
  // the model citizen, and what they were given for it
  s += citizen(270, 80, 2.05, { tone: 0 });
  s += P('M386,268 L376,318 L392,306 L400,322 L404,270Z', C.redD) + P('M398,268 L412,318 L420,300 L436,306 L414,262Z', C.redD);
  s += `<circle cx="400" cy="256" r="26" fill="${C.warm}"/><circle cx="400" cy="256" r="26" fill="none" stroke="${C.redD}" stroke-width="5"/><circle cx="400" cy="256" r="11" fill="${C.red}"/>`;
  return s;
};

const POSTERS = [
  { id: 'journey', n: 51, accent: 'cyan', head: [['IS YOUR JOURNEY', 72], ['NECESSARY?', 108]],
    small: ['The checkpoints are busy enough; stay in your own', 'district unless your shift requires it.'] },
  { id: 'model', n: 52, accent: 'red', head: [['BE A MODEL', 108], ['CITIZEN', 154]],
    small: ['Model citizens are waved through every checkpoint;', 'good standing has its rewards.'] },
];

Object.assign(res.DEFACE, {
  // (the question is left standing: what is painted over it is the answer)
  journey: { strike: [], words: [['ESCAPE', 384, 262, 156, -7, WHITE], ['THE CITY', 384, 436, 136, -7, ORANGE]], lam: [118, 118, 0.9, -8] },
  model: { strike: [0, 1], words: [['BE FREE', 376, 300, 136, -6, WHITE]], lam: [660, 120, 0.9, 8] },
});

// their own: SHE IS NOT YOUR MOTHER. Her portrait as a cut stencil, the halo they painted on her cracked
res.REBEL.rebel_mother = { paper: NEWS, art: () => {
  const k = 2.75, x = 384 - 85 * k, y = 84;
  let s = `<g filter="url(#brush)">`;
  s += `<circle cx="384" cy="${y + 74 * k}" r="${74 * k}" fill="none" stroke="${ORANGE}" stroke-width="24" stroke-dasharray="330 26 210 34 2000" transform="rotate(-118 384 ${y + 74 * k})"/>`;
  s += G(`translate(${x},${y}) scale(${k})`, [
    P('M48,84 L50,44 L68,22 L102,22 L120,44 L122,84 L115,102 L55,102Z', BLACK),
    P('M4,214 L22,166 L66,148 L104,148 L148,166 L166,214Z', BLACK),
    P('M66,120 L64,152 L85,164 L106,152 L104,120Z', NEWS), P('M92,122 L104,120 L106,152 L92,160Z', BLACK),
    P('M56,72 L62,50 L85,42 L108,50 L114,72 L112,100 L100,122 L85,130 L70,122 L58,100Z', NEWS),
    // (the owner, 5 December: "one half is red and evil looking while the other half of her face is as it
    // is now ... neutral/kind": her left half as the city paints her, her right half as she is)
    P('M85,42 L108,50 L114,72 L112,100 L100,122 L85,130Z', RED),
    P('M98,36 L60,42 L50,70 L53,92 L60,76 L74,62 L98,52Z', BLACK), P('M98,36 L110,44 L120,70 L117,92 L111,76 L105,60 L98,52Z', BLACK),
    // the kind half: a level brow, a soft eye, a closed mouth
    P('M63,73 L80,70 L80,73 L63,77Z', BLACK), P('M66,80 L80,80 L78,87 L68,87Z', BLACK), P('M71,82 L74,82 L74,84 L71,84Z', NEWS),
    P('M73,111 L85,109 L85,114 L76,114Z', BLACK),
    // the other half: the brow drawn down, the eye a slit, the mouth pulled up over a tooth, a line under the eye
    P('M88,78 L108,65 L110,70 L90,84Z', BLACK), P('M91,86 L107,77 L106,83 L94,90Z', BLACK), P('M97,84 L102,81 L102,84 L98,86Z', NEWS),
    P('M85,108 L103,100 L105,104 L96,113 L85,117Z', BLACK), P('M91,108 L97,105 L95,114Z', NEWS),
    P('M93,94 L107,87 L107,89 L94,96Z', BLACK),
    P('M85,84 L90,103 L81,103Z', BLACK),
    P('M64,150 L85,164 L106,152 L108,160 L85,174 L62,158Z', NEWS),
  ].join(''));
  s += R(40, 850, 688, 92, BLACK) + '</g>';
  s += stencil('SHE IS NOT', 384, 826, 104, BLACK) + stencil('YOUR MOTHER', 384, 930, 96, ORANGE);
  s += typed('Stop asking her permission.', 384, 984, 26);
  return s; }, lam: [668, 130, 0.8, 8] };

// their own: YOU ARE NOT ALONE. One of us at the foot of a trail of lambdas, others waiting along it
res.REBEL.rebel_alone = { paper: NEWS, art: () => {
  const fig = (x, y, k) => `<circle cx="${x}" cy="${y - 150 * k}" r="${21 * k}" fill="${BLACK}"/>` +
    P(`M${x - 30 * k},${y - 124 * k} L${x + 30 * k},${y - 124 * k} L${x + 38 * k},${y - 42 * k} L${x - 38 * k},${y - 42 * k}Z`, BLACK) +
    R(x - 30 * k, y - 44 * k, 25 * k, 44 * k, BLACK) + R(x + 5 * k, y - 44 * k, 25 * k, 44 * k, BLACK);
  // the trail: the nearest mark first, growing small with the distance, one of us waiting by each
  const trail = [[196, 620, 1.75, -6], [572, 500, 1.4, 8, 458, 566, 0.74], [214, 392, 1.1, -5, 318, 446, 0.58], [530, 300, 0.86, 6, 446, 344, 0.45], [282, 220, 0.66, -4, 348, 256, 0.34], [468, 156, 0.5, 4, 418, 184, 0.26]];
  let s = `<g filter="url(#brush)">`;
  for (const t of trail) if (t[4]) s += fig(t[4], t[5], t[6]);
  s += fig(384, 726, 1.0);
  s += R(40, 850, 688, 92, BLACK) + '</g>';
  // (each mark twice: once is thin on this paper)
  for (const [x, y, k, rot] of trail) s += lambda(x, y, k, ORANGE, rot) + lambda(x, y, k, ORANGE, rot);
  s += stencil('YOU ARE', 384, 826, 112, BLACK) + stencil('NOT ALONE', 384, 930, 100, ORANGE);
  s += typed('Follow the lambdas.', 384, 984, 28);
  return s; }, lam: [0, 0, 0, 0] };

// their own: FEED A STRANGER (its small words as the owner joined them, with a semicolon). One of us hands
// a hot bowl to someone they do not know
res.REBEL.rebel_feed = { paper: NEWS, art: () => {
  const arm = d => `<path d="${d}" stroke="${BLACK}" stroke-width="36" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
  let s = `<g filter="url(#brush)">`;
  // the one who gives, standing
  s += `<circle cx="236" cy="226" r="50" fill="${BLACK}"/>` + P('M176,292 L296,292 L318,610 L154,610Z', BLACK) + R(170, 606, 54, 94, BLACK) + R(248, 606, 54, 94, BLACK);
  s += arm('M282,330 L336,420 L392,436');
  // the stranger, smaller, a blanket round the shoulders
  s += `<circle cx="556" cy="318" r="44" fill="${BLACK}"/>` + P('M520,370 L592,370 L640,640 L470,640Z', BLACK) + R(494, 636, 48, 64, BLACK) + R(562, 636, 48, 64, BLACK);
  s += arm('M520,424 L480,452 L448,446');
  // the bowl between their hands, and its steam
  s += P('M352,404 L488,404 C484,452 456,478 420,478 C384,478 356,452 352,404Z', ORANGE) + R(344, 394, 152, 16, ORANGE);
  for (const x of [388, 420, 452]) s += `<path d="M${x},372 C${x - 16},352 ${x + 16},336 ${x},314 C${x - 14},296 ${x + 12},284 ${x},266" stroke="${ORANGE}" stroke-width="9" fill="none" stroke-linecap="round"/>`;
  s += R(40, 850, 688, 92, BLACK) + '</g>';
  s += stencil('FEED A', 384, 826, 120, BLACK) + stencil('STRANGER', 384, 930, 108, ORANGE);
  s += typed('They want us hungry and alone;', 384, 968, 24) + typed('be neither.', 384, 996, 24);
  return s; }, lam: [660, 130, 0.8, 8] };

module.exports = { ART, POSTERS };
