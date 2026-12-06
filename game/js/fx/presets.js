import { after, fx, n } from './index.js';
import { addShake, addShakeSmall } from './shake.js';
import { F_BURST, F_TRAIL, F_TWINKLE } from './sprites.js';

const rnd = (a = 1) => (Math.random() - 0.5) * 2 * a;
const TAU = Math.PI * 2;

export const COLORS = {
  white: [1.6, 1.5, 1.3], gold: [2.2, 1.5, 0.35], red: [2, 0.3, 0.25], green: [0.5, 2, 0.6],
  blue: [0.5, 1.2, 2.4], purple: [1.4, 0.5, 2.2], cyan: [0.4, 1.8, 2.2], orange: [2.2, 0.9, 0.2],
  pink: [2.2, 0.6, 1.3], bone: [0.95, 0.9, 0.78], dirt: [0.45, 0.33, 0.22],
};
export const FIREWORK_COLORS = [COLORS.gold, COLORS.red, COLORS.green, COLORS.blue, COLORS.purple, COLORS.cyan, COLORS.pink, COLORS.orange];

let deathBudget = 0;
export function resetFrameBudgets() { deathBudget = 14; }

function sphereBurst(layer, x, y, z, count, speed, life, size, color, opts) {
  for (let i = 0; i < count; i++) {
    const a = Math.random() * TAU, u = Math.random() * 2 - 1, s = Math.sqrt(1 - u * u), v = speed * (0.6 + Math.random() * 0.4);
    layer.emit(x, y, z, Math.cos(a) * s * v, u * v + (opts?.up ?? 0), Math.sin(a) * s * v, life * (0.7 + Math.random() * 0.6), size, 0, color, opts);
  }
}

export function hitSpark(x, y, z, color = COLORS.white, big = false) {
  sphereBurst(fx.glow, x, y, z, n(big ? 10 : 4), big ? 9 : 6, 0.25, big ? 0.5 : 0.35, color, { drag: 4 });
}

export function critBurst(x, y, z) {
  sphereBurst(fx.glow, x, y, z, n(14), 11, 0.35, 0.6, COLORS.gold, { drag: 5, flags: F_TWINKLE });
  fx.rings.ring(x, y - 0.8, z, 1.6, COLORS.gold, 0.25);
}

const DEATH_STYLES = {
  jelly: (x, y, z, c, s) => { for (let i = 0; i < n(10); i++) fx.chunks.emit(x, y, z, rnd(4), 4 + Math.random() * 5, rnd(4), 1.1, 0.18 * s, c); },
  soul: (x, y, z, c) => {
    for (let i = 0; i < n(16); i++) {
      const a = i / 16 * TAU;
      fx.glow.emit(x + Math.cos(a) * 0.4, y, z + Math.sin(a) * 0.4, -Math.sin(a) * 3, 2 + Math.random() * 3, Math.cos(a) * 3, 0.9, 0.5, 0, c, { drag: 1.5 });
    }
  },
  stone: (x, y, z, c, s) => {
    for (let i = 0; i < n(12); i++) fx.chunks.emit(x, y, z, rnd(6), 3 + Math.random() * 6, rnd(6), 1.6, (0.2 + Math.random() * 0.25) * s, c);
    dust(x, y - 0.5, z, 8, 1.4);
  },
  smoke: (x, y, z, c) => {
    for (let i = 0; i < n(8); i++) fx.smoke.emit(x + rnd(0.5), y, z + rnd(0.5), rnd(1), 1.5 + Math.random(), rnd(1), 1.2, 0.8, 2, c, { alpha: 0.6, drag: 1 });
  },
  bone: (x, y, z, c, s) => { for (let i = 0; i < n(8); i++) fx.chunks.emit(x, y, z, rnd(5), 4 + Math.random() * 5, rnd(5), 1.2, 0.14 * s, c); },
};

// Enemy death: colored burst plus a style-specific debris type.
export function deathBurst(x, y, z, color, size = 1, style = 'bone', glowColor = COLORS.white) {
  if (deathBudget <= 0) { fx.glow.emit(x, y + 0.8, z, 0, 2, 0, 0.3, 0.8, 0, glowColor); return; }
  deathBudget--;
  sphereBurst(fx.glow, x, y + 0.8 * size, z, n(8), 7, 0.35, 0.45 * size, glowColor, { drag: 4, up: 2 });
  (DEATH_STYLES[style] ?? DEATH_STYLES.bone)(x, y + 0.7 * size, z, color, size);
  addShakeSmall(0.03 * size);
}

export function eliteDeath(x, y, z) {
  sphereBurst(fx.glow, x, y + 1, z, n(40), 12, 0.7, 0.7, COLORS.gold, { drag: 3, flags: F_TWINKLE, grav: 4 });
  fx.rings.ring(x, y, z, 5, COLORS.gold, 0.5);
  fx.rings.pillar(x, y, z, 1.2, 8, COLORS.gold, 0.6);
  fx.lights.flash(x, y + 2, z, [1, 0.8, 0.3], 40, 0.35);
  addShake(0.3);
}

export function dust(x, y, z, count = 6, size = 1, color = [0.55, 0.47, 0.38]) {
  for (let i = 0; i < n(count); i++) {
    const a = Math.random() * TAU, v = 1.5 + Math.random() * 2;
    fx.smoke.emit(x, y + 0.2, z, Math.cos(a) * v, 0.5 + Math.random(), Math.sin(a) * v, 0.7, 0.5 * size, 1.4 * size, color, { alpha: 0.55, drag: 3 });
  }
}

export function dustColumn(x, y, z, r = 2) {
  for (let i = 0; i < n(18); i++) {
    const a = Math.random() * TAU, d = Math.random() * r;
    fx.smoke.emit(x + Math.cos(a) * d, y, z + Math.sin(a) * d, Math.cos(a) * 2, 3 + Math.random() * 4, Math.sin(a) * 2, 1, 0.8, 2.4, [0.6, 0.52, 0.42], { alpha: 0.6, drag: 2 });
  }
  for (let i = 0; i < n(10); i++) fx.chunks.emit(x + rnd(r * 0.5), y + 0.2, z + rnd(r * 0.5), rnd(4), 6 + Math.random() * 6, rnd(4), 1.2, 0.15 + Math.random() * 0.2, COLORS.dirt);
}

export function explosion(x, y, z, radius, color = COLORS.orange) {
  sphereBurst(fx.glow, x, y + 0.5, z, n(30), radius * 4, 0.45, radius * 0.45, color, { drag: 4, up: 2 });
  sphereBurst(fx.glow, x, y + 0.5, z, n(12), radius * 2, 0.3, radius * 0.9, [2.4, 2, 1.2], { drag: 6 });
  for (let i = 0; i < n(14); i++) fx.chunks.emit(x, y + 0.4, z, rnd(radius * 2.5), 5 + Math.random() * 8, rnd(radius * 2.5), 1.4, 0.15 + Math.random() * 0.2, [0.2, 0.17, 0.16]);
  for (let i = 0; i < n(10); i++) fx.smoke.emit(x + rnd(radius * 0.4), y + 0.6, z + rnd(radius * 0.4), rnd(2), 2 + Math.random() * 2, rnd(2), 1.4, radius * 0.4, radius * 0.9, [0.25, 0.22, 0.22], { alpha: 0.65, drag: 1.5 });
  fx.rings.ring(x, y, z, radius * 1.3, color, 0.4);
  fx.decals.add('scorch', x, y, z, radius * 0.9, [0.08, 0.06, 0.06], 6, 0.7);
  fx.lights.flash(x, y + 1.5, z, [1, 0.6, 0.25], 45, 0.3, radius * 4);
  fx.post?.chroma(0.025);
  addShake(0.25);
}

export function shockwave(x, y, z, r, color = COLORS.white) {
  fx.rings.ring(x, y, z, r, color, 0.35);
  fx.rings.ring(x, y, z, r * 0.7, [0.9, 0.75, 0.5], 0.5);
  fx.decals.add('crack', x, y, z, r * 0.55, [0.1, 0.08, 0.06], 4, 0.6);
  for (let i = 0; i < n(16); i++) {
    const a = i / 16 * TAU;
    fx.smoke.emit(x + Math.cos(a) * 0.8, y + 0.2, z + Math.sin(a) * 0.8, Math.cos(a) * r * 2.4, 0.6, Math.sin(a) * r * 2.4, 0.45, 0.6, 1.6, [0.6, 0.52, 0.42], { alpha: 0.55, drag: 4 });
  }
  addShake(0.08);
}

export function levelUp(x, y, z) {
  fx.rings.pillar(x, y, z, 1.4, 14, COLORS.gold, 1.1);
  for (let i = 0; i < 3; i++) after(i * 0.12, () => fx.rings.ring(x, y, z, 6 + i * 2, COLORS.gold, 0.6));
  for (let i = 0; i < n(40); i++) {
    const a = Math.random() * TAU, d = Math.random() * 1.2;
    fx.glow.emit(x + Math.cos(a) * d, y + Math.random(), z + Math.sin(a) * d, 0, 5 + Math.random() * 8, 0, 1, 0.45, 0, COLORS.gold, { drag: 1.5, flags: F_TWINKLE });
  }
  fx.lights.flash(x, y + 2, z, [1, 0.85, 0.4], 40, 0.5, 18);
  fx.post?.flash([1, 0.95, 0.8], 0.22);
  addShake(0.2);
}

export function gemSparkle(x, y, z, color) {
  fx.glow.emit(x + rnd(0.3), y + rnd(0.3), z + rnd(0.3), 0, 0.6, 0, 0.5, 0.35, 0, color, { flags: F_TWINKLE });
}

export function gemTrail(x, y, z, color) {
  fx.glow.emit(x, y, z, 0, 0, 0, 0.25, 0.3, 0, color);
}

export function gemCollect(x, y, z, color) {
  fx.rings.ring(x, y - 0.9, z, 1.2, color, 0.25, 0.4);
  sphereBurst(fx.glow, x, y, z, n(3), 3, 0.25, 0.25, color, { drag: 4 });
}

export function gemMerge(x, y, z, color) {
  fx.rings.ring(x, y - 0.4, z, 1.6, color, 0.2, 0.35);
  sphereBurst(fx.glow, x, y, z, n(6), 4, 0.3, 0.3, color, { drag: 5, flags: F_TWINKLE });
}

export function hurtBurst(x, y, z) {
  sphereBurst(fx.glow, x, y + 1, z, n(14), 8, 0.4, 0.45, COLORS.red, { drag: 4 });
  for (let i = 0; i < n(6); i++) fx.chunks.emit(x, y + 1, z, rnd(4), 3 + Math.random() * 4, rnd(4), 0.8, 0.12, [0.95, 0.9, 0.8]);
  fx.post?.hurt(0.7);
  fx.post?.chroma(0.03);
  addShake(0.35);
}

// Faint body-shaped glow column left behind when running fast; strength 0..1.
export function speedGhost(x, y, z, strength) {
  const c = [0.35 * strength, 0.9 * strength, 1.4 * strength];
  for (const h of [0.35, 0.9, 1.45]) fx.glow.emit(x + rnd(0.1), y + h, z + rnd(0.1), 0, 0, 0, 0.28, 0.9, 0.3, c, { alpha: 0.5 });
}

export function landing(x, y, z, impact) {
  dust(x, y, z, Math.round(4 + impact * 6), 0.6 + impact * 0.5);
}

export function splash(x, y, z) {
  for (let i = 0; i < n(4); i++) {
    fx.glow.emit(x + rnd(0.4), y + 0.05, z + rnd(0.4), rnd(1.5), 2.5 + Math.random() * 2, rnd(1.5), 0.45, 0.25, 0.1,
      [0.6, 0.9, 1.2], { grav: 12, alpha: 0.8 });
  }
  if (Math.random() < 0.5) fx.rings.ring(x, y - 0.1, z, 1.2, [0.35, 0.55, 0.7], 0.5, 0.2);
}

export function spawnPuff(x, y, z, flying) {
  if (flying) { fx.glow.emit(x, y + 1.5, z, 0, 0, 0, 0.4, 1.6, 0, [0.4, 0.3, 0.6]); return; }
  dust(x, y, z, 3, 0.9);
  for (let i = 0; i < n(3); i++) fx.chunks.emit(x, y + 0.1, z, rnd(2), 3 + Math.random() * 3, rnd(2), 0.7, 0.14, COLORS.dirt);
}

export function frostBurst(x, y, z) {
  sphereBurst(fx.glow, x, y + 1, z, n(10), 4, 0.6, 0.4, [0.7, 1.4, 2.2], { drag: 3, flags: F_TWINKLE });
}

export function shockSpark(x, y, z) {
  fx.glow.emit(x + rnd(0.4), y + 0.6 + Math.random(), z + rnd(0.4), rnd(3), rnd(3), rnd(3), 0.12, 0.35, 0, COLORS.cyan);
}

// Jagged bolt between two points, plus impact flash at the end.
export function lightning(x0, y0, z0, x1, y1, z1, color = COLORS.cyan, width = 0.22, life = 0.18) {
  const pts = new Float32Array(30);
  const len = Math.hypot(x1 - x0, y1 - y0, z1 - z0), jit = Math.min(1.2, len * 0.12);
  for (let i = 0; i < 10; i++) {
    const t = i / 9, j = i === 0 || i === 9 ? 0 : jit;
    pts[i * 3] = x0 + (x1 - x0) * t + rnd(j); pts[i * 3 + 1] = y0 + (y1 - y0) * t + rnd(j); pts[i * 3 + 2] = z0 + (z1 - z0) * t + rnd(j);
  }
  fx.ribbons.bolt(pts, color, width, life);
  fx.ribbons.bolt(pts, [2.2, 2.2, 2.4], width * 0.35, life * 0.8);
  sphereBurst(fx.glow, x1, y1, z1, n(5), 5, 0.2, 0.4, color, { drag: 4 });
}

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

export function bossArrive(x, y, z) {
  fx.post?.darken(0.35);
  after(1.6, () => fx.post?.darken(0));
  for (let i = 0; i < 5; i++) {
    after(i * 0.22, () => {
      const bx = x + rnd(5), bz = z + rnd(5), gy = fx.groundAt(bx, bz);
      lightning(bx + rnd(3), gy + 30, bz + rnd(3), bx, gy, bz, COLORS.red, 0.5, 0.3);
      fx.decals.add('crack', bx, gy, bz, 2.5, [0.12, 0.02, 0.02], 8, 0.8);
      fx.lights.flash(bx, gy + 3, bz, [1, 0.2, 0.15], 60, 0.25, 25);
      addShake(0.25);
    });
  }
}

export function bossSlam(x, y, z) {
  dustColumn(x, y, z, 3.5);
  fx.rings.ring(x, y, z, 7, COLORS.orange, 0.5);
  fx.decals.add('crack', x, y, z, 4, [0.1, 0.08, 0.06], 6, 0.8);
  fx.post?.chroma(0.03);
  addShake(0.6);
}

export function bossDeath(x, y, z) {
  for (let i = 0; i < 5; i++) after(i * 0.18, () => explosion(x + rnd(2.5), y + Math.random() * 2, z + rnd(2.5), 2.5, i % 2 ? COLORS.orange : COLORS.gold));
  after(1, () => fireworks(x, y, z, 8, 2));
  fx.post?.flash([1, 1, 1], 0.6);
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
