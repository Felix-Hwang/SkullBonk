import { rnd, sphereBurst, TAU } from './emit.js';
import { after, fx, n } from './index.js';
import { COLORS, explosion, FIREWORK_COLORS } from './presets.js';
import { kickFov } from './punch.js';
import { addShake } from './shake.js';
import { F_BURST, F_TRAIL, F_TWINKLE } from './sprites.js';

export function rarityBeam(x, y, z, color, life = 1.6, size = 1) {
  fx.rings.pillar(x, y, z, 0.9 * size, 18, color, life);
  fx.rings.pillar(x, y, z, 2 * size, 10, color.map(c => c * 0.35), life * 0.7);
  fx.rings.ring(x, y, z, 5 * size, color, 0.6);
  fx.lights.flash(x, y + 2, z, color.map(c => Math.min(1, c / 2)), 50, 0.8, 16);
}

// Fireworks: rockets streak upward with spark trails and burst into colored spheres at the apex.
export function fireworks(x, y, z, rockets = 6, volleys = 1, palette = FIREWORK_COLORS, gap = 0.7) {
  for (let v = 0; v < volleys; v++) {
    for (let i = 0; i < rockets; i++) {
      after(v * gap + i * 0.08, () => {
        const vy = 9.5 + Math.random() * 2.5, g = 9;
        const color = palette[Math.floor(Math.random() * palette.length)];
        fx.glow.emit(x + rnd(0.3), y + 0.6, z + rnd(0.3), rnd(4), vy, rnd(4), vy / g, 0.55, 0.45, color,
          { grav: g, flags: F_TRAIL | F_BURST });
      });
    }
  }
}

export function initFireworkBurst() {
  fx.glow.onBurst = (layer, k) => {
    const c = [layer.r[k], layer.g[k], layer.b[k]], x = layer.px[k], y = layer.py[k], z = layer.pz[k];
    sphereBurst(layer, x, y, z, n(70), 8, 1.6, 0.5, c, { drag: 1.6, grav: 3, flags: F_TWINKLE });
    sphereBurst(layer, x, y, z, n(10), 2.5, 0.4, 0.8, [1.6, 1.5, 1.3], { drag: 3 });
    fx.lights.flash(x, y, z, c.map(v => Math.min(1, v / 2)), 30, 0.4, 24);
  };
}

export function bossDeath(x, y, z) {
  for (let i = 0; i < 5; i++) after(i * 0.18, () => explosion(x + rnd(2.5), y + Math.random() * 2, z + rnd(2.5), 2.5, i % 2 ? COLORS.orange : COLORS.gold));
  after(1, () => fireworks(x, y, z, 8, 2));
  fx.post?.flash([1, 1, 1], 0.6);
  fx.post?.punch(0.06);
  kickFov(9);
}

const CHEST_FX = [
  { rockets: 8, volleys: 2, beams: 1, shower: 36 },
  { rockets: 10, volleys: 3, beams: 2, shower: 56 },
  { rockets: 12, volleys: 4, beams: 2, shower: 80 },
  { rockets: 14, volleys: 5, beams: 3, shower: 110 },
];
const WAVE_GAP = 0.8;
const GEM_COLORS = [[1, 0.8, 0.2], [1, 0.3, 0.4], [0.3, 0.8, 1], [0.5, 1, 0.4]];
const lighten = color => color.map(v => Math.min(1, 0.5 + v * 0.25));
const chestPalette = color => [color, color, ...FIREWORK_COLORS];

function gemShower(x, y, z, count) {
  for (let i = 0; i < n(count); i++) {
    const a = Math.random() * TAU, v = 3 + Math.random() * 5;
    fx.chunks.emit(x, y + 0.8, z, Math.cos(a) * v, 7 + Math.random() * 7, Math.sin(a) * v, 2.2, 0.12 + Math.random() * 0.08, GEM_COLORS[i % 4], 14);
  }
}

function gemRain(x, y, z, count) {
  for (let i = 0; i < n(count); i++) {
    fx.chunks.emit(x + rnd(5), y + 9 + Math.random() * 3, z + rnd(5), rnd(1.5), -2, rnd(1.5), 1.8, 0.1 + Math.random() * 0.08, GEM_COLORS[i % 4], 14);
  }
}

function chestWave(x, y, z, wave, color, shower) {
  fx.rings.ring(x, y, z, 6 + wave * 2.5, color, 0.6);
  fx.lights.flash(x, y + 2.5, z, lighten(color), 60, 0.45, 30);
  gemShower(x, y, z, shower);
  gemRain(x, y, z, shower * 0.5);
}

// The big burst when a chest opens: more rockets and waves per rarity, shockwaves, beams, a gem shower and screen flash.
export function chestFireworks(x, y, z, rarity, color) {
  const c = CHEST_FX[rarity];
  fireworks(x, y, z, c.rockets, c.volleys, chestPalette(color), WAVE_GAP);
  for (let w = 0; w < c.volleys; w++) after(w * WAVE_GAP, () => chestWave(x, y, z, w, color, c.shower / c.volleys));
  for (let b = 0; b < c.beams; b++) {
    after(b * 0.25, () => rarityBeam(x + (b ? rnd(2) : 0), y, z + (b ? rnd(2) : 0), color, 1.6 + b * 0.3, b ? 0.7 : 1));
  }
  fx.post?.flash(lighten(color), 0.3 + rarity * 0.1);
  if (rarity >= 1) fx.post?.chroma(0.02 + rarity * 0.01);
  addShake(0.25 + rarity * 0.05);
}

// The second burst when the reward is revealed in the overlay.
export function chestReveal(x, y, z, rarity, color) {
  const c = CHEST_FX[rarity];
  fireworks(x, y, z, Math.round(c.rockets * 0.6), rarity >= 2 ? 2 : 1, chestPalette(color), WAVE_GAP);
  rarityBeam(x, y, z, color, 1.2, 1.2);
  fx.rings.ring(x, y, z, 9, color, 0.7);
  gemShower(x, y, z, c.shower * 0.5);
  fx.post?.flash(lighten(color), 0.2 + rarity * 0.05);
  addShake(0.15);
}
