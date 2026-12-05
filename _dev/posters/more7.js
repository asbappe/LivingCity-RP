// More posters, batch 8 (the owner, 5 December): past, hoarding, hands for the Director's roll, and the
// Resistance's rebel_mask. The words follow POSTER_BRIEF.md, "How the owner words them". Drawn by gen.js.
const { C, P, R, G, rays, emblem, palm } = require('./lib.js');
const { walker, skyline } = require('./dreamkit.js');
const res = require('./art3.js');
const { WHITE, ORANGE, BLACK, NEWS, stencil, typed } = res;

const ART = {};

// DON'T LOOK BACK: a citizen walks to the lit city and its Citadel; the old town is dark behind them
ART.past = () => {
  let s = `<defs><linearGradient id="pastDusk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${C.night}" stop-opacity=".9"/><stop offset=".55" stop-color="${C.night}" stop-opacity="0"/></linearGradient>` +
    `<clipPath id="pastCity"><rect x="384" y="0" width="336" height="620"/></clipPath></defs>`;
  s += R(0, 0, 720, 620, C.slate) + rays(548, 470, 36, 1100, C.slate2, 180, 360);
  s += `<circle cx="548" cy="470" r="212" fill="${C.warm}"/><circle cx="548" cy="470" r="150" fill="#f6edc8"/>`;
  // the Citadel
  s += P('M520,0 L580,0 L602,480 L496,480Z', C.ink) + P('M520,0 L540,0 L530,480 L496,480Z', C.slate2);
  s += P('M580,70 L626,124 L620,306 L588,276Z', C.ink) + P('M512,160 L474,204 L482,366 L506,336Z', C.slate2);
  for (let i = 0; i < 5; i++) s += R(552, 60 + i * 74, 9, 26, C.cyan);
  // the new city, lit
  s += `<g clip-path="url(#pastCity)">${skyline(478, C.ink, C.warm, 41, 110)}</g>`;
  // the old town: broken walls, no light
  s += P('M0,478 L0,318 L24,306 L40,344 L64,292 L86,352 L86,478Z', C.night) + P('M98,478 L98,366 L122,336 L140,378 L162,348 L178,398 L178,478Z', C.night);
  s += P('M192,478 L192,402 L216,382 L234,418 L262,398 L262,478Z', C.night) + P('M276,478 L276,432 L300,418 L316,444 L332,436 L332,478Z', C.night);
  for (const [x, y] of [[14, 362], [48, 362], [14, 410], [112, 396], [146, 420], [206, 430]]) s += R(x, y, 15, 24, C.slate);
  s += `<path d="M352,478 L352,404 L330,392" stroke="${C.night}" stroke-width="7" fill="none"/>`;
  s += R(0, 0, 720, 620, 'url(#pastDusk)');
  // the ground, the road to the city
  s += R(0, 474, 720, 146, C.slate2) + P('M-20,620 L-20,548 L720,484 L720,524 L330,620Z', C.slate3);
  for (let i = 0; i < 5; i++) s += P(`M${90 + i * 130},${574 - i * 14} L${150 + i * 130},${568 - i * 14} L${150 + i * 130},${574 - i * 14} L${90 + i * 130},${580 - i * 14}Z`, C.paper, 'opacity=".5"');
  s += P('M270,604 L40,620 L40,606 L262,590Z', C.ink, 'opacity=".55"');
  s += walker(226, 292, 1.2);
  return s;
};

// HOARDING IS THEFT: a board lifted on a stash, a unit's torch on it
ART.hoarding = () => {
  let s = R(0, 0, 720, 620, C.ink);
  // the floor from above: long narrow boards
  for (let i = 0; i < 13; i++) {
    const y = i * 52 - 6, x = (i * 257 + 90) % 720;
    s += R(0, y, 720, 48, i % 2 ? C.slate2 : '#2c3f54') + R(0, y + 14, 720, 2, C.slate3, 'opacity=".35"') + R(0, y + 33, 720, 2, C.ink, 'opacity=".3"');
    s += R(x, y, 5, 48, C.ink) + `<circle cx="${x - 12}" cy="${y + 12}" r="3" fill="${C.ink}"/><circle cx="${x - 12}" cy="${y + 36}" r="3" fill="${C.ink}"/><circle cx="${x + 17}" cy="${y + 12}" r="3" fill="${C.ink}"/><circle cx="${x + 17}" cy="${y + 36}" r="3" fill="${C.ink}"/>`;
  }
  // the hole, and what is in it
  s += R(176, 202, 308, 208, C.night) + R(318, 202, 26, 208, '#1b2735') + R(176, 202, 308, 20, '#000', 'opacity=".5"');
  const packet = (x, y, rot) => G(`translate(${x},${y}) rotate(${rot})`, R(0, 0, 118, 80, C.paper) + R(0, 0, 118, 24, C.red) + emblem(10, 34, 0.74, C.slate) + R(50, 38, 56, 7, C.steel) + R(50, 52, 56, 7, C.steel) + R(50, 66, 34, 7, C.steel));
  const tin = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${C.steel2}"/><circle cx="${x}" cy="${y}" r="${r * 0.74}" fill="none" stroke="${C.steel}" stroke-width="5"/><ellipse cx="${x + r * 0.2}" cy="${y - r * 0.24}" rx="${r * 0.26}" ry="${r * 0.17}" fill="none" stroke="${C.slate}" stroke-width="4"/>`;
  s += packet(196, 232, -6) + packet(204, 322, 5) + tin(368, 372, 32) + tin(398, 266, 40) + tin(434, 352, 40);
  for (const [x, y] of [[352, 318], [364, 326]]) s += `<circle cx="${x}" cy="${y}" r="13" fill="${C.warm}"/><circle cx="${x}" cy="${y}" r="7" fill="none" stroke="${C.ink}" stroke-width="2.5" opacity=".6"/>`;
  // the boards that were over it
  const board = (x, y, rot, len) => G(`translate(${x},${y}) rotate(${rot})`, R(10, 12, len, 48, '#000', 'opacity=".45"') + R(0, 0, len, 48, C.slate3) + R(0, 0, len, 8, C.steel) + R(0, 26, len, 2, C.ink, 'opacity=".3"') +
    `<circle cx="14" cy="16" r="3.5" fill="${C.ink}"/><circle cx="14" cy="36" r="3.5" fill="${C.ink}"/><circle cx="${len - 14}" cy="16" r="3.5" fill="${C.ink}"/><circle cx="${len - 14}" cy="36" r="3.5" fill="${C.ink}"/>`);
  s += board(410, 500, -20, 310) + board(24, 452, 12, 250) + board(60, 548, -5, 280);
  // the torch's light
  s += P('M596,66 L150,172 L510,448 L616,96Z', C.warm, 'opacity=".2"') + `<ellipse cx="330" cy="310" rx="250" ry="200" fill="${C.warm}" opacity=".26"/>`;
  // the torch, in a unit's glove
  s += G('translate(606,82) rotate(140)', R(-290, -38, 170, 76, C.slate) + R(-176, -38, 26, 76, C.red) + R(-150, -18, 118, 36, C.ink) + R(-150, -18, 118, 8, C.slate3) +
    P('M0,-32 L-36,-22 L-36,22 L0,32Z', C.steel2) + R(-5, -32, 9, 64, C.warm) +
    R(-128, -30, 66, 60, '#141c26') + R(-112, -30, 4, 60, C.slate2) + R(-96, -30, 4, 60, C.slate2) + R(-80, -30, 4, 60, C.slate2));
  return s;
};

// NOW WASH YOUR HANDS: two hands under the tap, a bar of soap
ART.hands = () => {
  const W = '#bfe9f0';
  const drop = (x, y, k) => P(`M${x},${y - 18 * k} C${x + 11 * k},${y - 2 * k} ${x + 11 * k},${y + 11 * k} ${x},${y + 11 * k} C${x - 11 * k},${y + 11 * k} ${x - 11 * k},${y - 2 * k} ${x},${y - 18 * k}Z`, W);
  const spark = (x, y, r) => P(`M${x},${y - r} L${x + r * 0.22},${y - r * 0.22} L${x + r},${y} L${x + r * 0.22},${y + r * 0.22} L${x},${y + r} L${x - r * 0.22},${y + r * 0.22} L${x - r},${y} L${x - r * 0.22},${y - r * 0.22}Z`, C.paper);
  let s = R(0, 0, 720, 620, C.slate) + rays(360, 400, 30, 1000, C.slate2, 0, 360);
  s += `<circle cx="360" cy="400" r="226" fill="${C.cyan}" opacity=".14"/>`;
  // the basin
  s += `<ellipse cx="360" cy="660" rx="450" ry="150" fill="${C.ink}"/><ellipse cx="360" cy="660" rx="450" ry="150" fill="none" stroke="${C.steel}" stroke-width="10"/>`;
  // the tap, from the wall at the right
  s += R(452, 92, 268, 46, C.steel) + R(452, 92, 268, 13, C.steel2) + R(690, 70, 30, 90, C.slate3);
  s += P('M322,92 L470,92 L470,138 L392,138 L392,206 L322,206Z', C.steel) + P('M322,92 L470,92 L470,105 L338,105 L338,206 L322,206Z', C.steel2) + R(312, 204, 90, 16, C.ink);
  s += R(420, 54, 16, 40, C.ink) + `<rect x="374" y="32" width="108" height="26" rx="13" fill="${C.red}"/><rect x="374" y="32" width="108" height="9" rx="4.5" fill="#d9604f"/>`;
  // the water
  s += R(344, 220, 26, 196, W) + R(349, 220, 6, 196, '#ffffff', 'opacity=".7"');
  // the hands, and their sleeves
  const hand = G('translate(316,352) rotate(50) scale(1.5)', R(14, 172, 76, 170, C.blue) + R(14, 172, 76, 14, C.blueD) + palm(0, 0, 1, C.paper) + P('M52,96 L80,84 L82,172 L60,172Z', C.steel, 'opacity=".35"'));
  s += hand + G('translate(714,0) scale(-1,1)', hand);
  for (const [x, y, k] of [[250, 326, 1.2], [468, 330, 1.2], [196, 404, 0.9], [524, 398, 0.9], [300, 282, 0.8], [420, 276, 0.8], [357, 470, 1.1], [330, 520, 0.8], [386, 528, 0.8]]) s += drop(x, y, k);
  for (const [x, y, r] of [[150, 250, 26], [236, 196, 14], [560, 250, 18], [108, 340, 12]]) s += spark(x, y, r);
  // the soap, on its shelf
  s += R(540, 392, 180, 14, C.steel) + R(540, 406, 180, 6, C.ink);
  s += G('translate(568,340) rotate(-4)', `<rect x="0" y="0" width="128" height="54" rx="20" fill="${C.warm}"/><rect x="10" y="6" width="108" height="14" rx="7" fill="#f6edc8"/><rect x="34" y="24" width="60" height="18" rx="9" fill="none" stroke="#c9b67c" stroke-width="4"/>`);
  for (const [x, y, r] of [[556, 330, 12], [574, 306, 8], [706, 326, 10], [690, 300, 6]]) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${C.paper}" stroke-width="3" opacity=".85"/>`;
  return s;
};

const POSTERS = [
  { id: 'past', n: 39, accent: 'cyan', head: [['DON’T', 170], ['LOOK BACK', 118]],
    small: ['The old world couldn’t protect you;', 'your Administrator can.'] },
  { id: 'hoarding', n: 40, accent: 'red', head: [['HOARDING', 134], ['IS THEFT', 134]],
    small: ['Take only what you’re given; what you hide,', 'you’ve stolen from your neighbour.'] },
  { id: 'hands', n: 41, accent: 'cyan', head: [['NOW WASH', 134], ['YOUR HANDS', 107]],
    small: ['Filth breeds disease, and disease', 'keeps you from your shift.'] },
];

Object.assign(res.DEFACE, {
  past: { strike: [0], words: [['REMEMBER', 384, 236, 128, -7, WHITE]], lam: [130, 572, 0.9, -8] },
  hoarding: { strike: [1], words: [['THEY HOARD', 384, 150, 100, -5, WHITE], ['IT ALL', 384, 586, 136, -5, ORANGE]], lam: [110, 400, 0.9, -8] },
  hands: { strike: [0], words: [['THEIRS', 190, 168, 92, -7, WHITE], ['ARE BLOODY', 384, 606, 104, -5, ORANGE]], lam: [110, 430, 0.9, -8] },
});

// their own: TAKE OFF THE MASK (half the face a unit's mask, coming away; half the person under it)
res.REBEL.rebel_mask = { paper: NEWS, art: () => {
  let s = `<g filter="url(#brush)">`;
  // the person
  s += `<path d="M384,120 C474,122 544,184 550,284 C556,366 530,472 470,530 C440,558 410,570 384,572" fill="none" stroke="${BLACK}" stroke-width="16" stroke-linecap="round"/>`;
  s += P('M384,112 C478,112 552,178 558,292 C528,232 474,204 384,200Z', BLACK);
  s += P('M550,300 C580,296 584,356 548,362Z', BLACK);
  s += `<path d="M418,306 Q462,266 508,306 Q462,338 418,306Z" fill="none" stroke="${BLACK}" stroke-width="11" stroke-linejoin="round"/><circle cx="462" cy="304" r="15" fill="${BLACK}"/>`;
  s += `<path d="M414,258 Q462,232 512,256" fill="none" stroke="${BLACK}" stroke-width="12" stroke-linecap="round"/>`;
  s += `<path d="M392,330 L410,404 L390,412" fill="none" stroke="${BLACK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`;
  s += `<path d="M392,470 Q432,478 468,456" fill="none" stroke="${BLACK}" stroke-width="12" stroke-linecap="round"/>`;
  // the mask, pulled off to the side
  s += G('translate(-40,4) rotate(-7 384 572)',
    P('M384,112 L300,120 L234,164 L212,258 L220,402 L260,504 L330,562 L384,572Z', BLACK) +
    `<circle cx="298" cy="300" r="56" fill="${NEWS}"/><circle cx="298" cy="300" r="36" fill="${ORANGE}"/>` +
    `<path d="M384,400 A70,70 0 0 0 384,540Z" fill="${NEWS}"/><path d="M384,428 A42,42 0 0 0 384,512Z" fill="${BLACK}"/>` +
    P('M212,258 L160,240 L156,286 L214,300Z', BLACK) + R(300, 136, 84, 12, NEWS));
  s += '</g>';
  s += stencil('TAKE OFF', 384, 786, 104, BLACK) + stencil('THE MASK', 384, 910, 104, ORANGE) + stencil('THE MASK', 384, 910, 104, ORANGE);
  s += typed('You were one of us once.', 384, 956, 24) + typed('You still can be.', 384, 986, 24);
  return s; }, lam: [650, 150, 0.8, 8] };

module.exports = { ART, POSTERS };
