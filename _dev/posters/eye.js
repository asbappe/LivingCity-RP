// The owner's eye as a poster (4 December: "can we add this as a combine propaganda poster?"): NOTHING
// IS UNSEEN. Kind "unseen", one of the Director of Propaganda's hand-hung posters
// (entities/lc_civposter.lua). The eye is the owner's own picture (eye_art.png, its white paper keyed
// out); the rest is drawn here. Drawn by gen.js.
const fs = require('fs'), path = require('path');
const { C, R, rays } = require('./lib.js');
const { skyline } = require('./dreamkit.js');

const EYE = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'eye_art.png')).toString('base64');
const W = 580, H = 364; // (eye_art.png)

const ART = {};
ART.unseen = () => {
  let s = R(0, 0, 720, 610, C.night) + rays(360, 262, 44, 1000, C.night2, 0, 360);
  s += `<ellipse cx="360" cy="262" rx="330" ry="210" fill="${C.cyanD}" opacity=".16" filter="url(#soft)"/>`;
  s += skyline(500, '#0a111b', C.cyanD, 31, 120) + R(0, 496, 720, 114, '#0a111b');
  s += `<image href="${EYE}" x="${360 - W / 2}" y="${262 - H / 2}" width="${W}" height="${H}"/>`;
  return s;
};

const POSTERS = [
  { id: 'unseen', n: 19, accent: 'cyan', dark: true, head: [['NOTHING', 150], ['IS UNSEEN', 118]],
    small: ['Cameras and scanners keep your block safe.', 'Only traitors cover their face.'] },
];

module.exports = { ART, POSTERS };
