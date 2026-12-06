import { offCooldown, resetBudgets, takeBudget } from './budget.js';
import { fanBurst, flatBurst, jaggedPoints, rnd, sphereBurst, TAU } from './emit.js';
import { after, fx, n } from './index.js';
import { kickFov } from './punch.js';
import { addShake, addShakeSmall } from './shake.js';
import { F_TWINKLE } from './sprites.js';
import { hitstop } from './time.js';

export const COLORS = {
  white: [1.6, 1.5, 1.3], gold: [2.2, 1.5, 0.35], red: [2, 0.3, 0.25], green: [0.5, 2, 0.6],
  blue: [0.5, 1.2, 2.4], purple: [1.4, 0.5, 2.2], cyan: [0.4, 1.8, 2.2], orange: [2.2, 0.9, 0.2],
  pink: [2.2, 0.6, 1.3], bone: [0.95, 0.9, 0.78], dirt: [0.45, 0.33, 0.22],
};
export const FIREWORK_COLORS = [COLORS.gold, COLORS.red, COLORS.green, COLORS.blue, COLORS.purple, COLORS.cyan, COLORS.pink, COLORS.orange];

let deathBudget = 0;
export function resetFrameBudgets() { deathBudget = 14; resetBudgets(); }

// Impact sparks; (dirX, dirZ) is the push direction and adds a few streaks flying that way.
export function hitSpark(x, y, z, color = COLORS.white, big = false, dirX = 0, dirZ = 0) {
  sphereBurst(fx.glow, x, y, z, n(big ? 10 : 4), big ? 9 : 6, 0.25, big ? 0.5 : 0.35, color, { drag: 4 });
  if (!takeBudget('hit', 10)) return;
  fx.glow.emit(x, y, z, 0, 0, 0, 0.09, big ? 1.9 : 1.1, 0.3, [2, 1.9, 1.7], { alpha: 0.75 });
  if (dirX || dirZ) fanBurst(fx.glow, x, y, z, Math.atan2(dirX, dirZ), 0.5, n(big ? 5 : 2), 15, 0.16, 0.22, color, { drag: 3 });
}

export function critBurst(x, y, z) {
  sphereBurst(fx.glow, x, y, z, n(18), 11, 0.35, 0.6, COLORS.gold, { drag: 5, flags: F_TWINKLE });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.16, 3.2, 1, [2.4, 2, 0.9]);
  if (takeBudget('critRing', 2)) fx.rings.ring(x, y - 0.8, z, 1.8, COLORS.gold, 0.25);
  if (!offCooldown('critKick', 150)) return;
  kickFov(1.4);
  fx.post?.punch(0.012);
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
  flatBurst(fx.glow, x, y + 0.15, z, n(6), 5 * size, 0.3, 0.3 * size, glowColor, { drag: 3 });
  fx.glow.emit(x, y + 0.8 * size, z, rnd(0.5), 3.5, rnd(0.5), 0.8, 0.45, 0.1, glowColor, { drag: 1.5, flags: F_TWINKLE });
  addShakeSmall(0.03 * size);
}

export function eliteDeath(x, y, z) {
  sphereBurst(fx.glow, x, y + 1, z, n(40), 12, 0.7, 0.7, COLORS.gold, { drag: 3, flags: F_TWINKLE, grav: 4 });
  fx.rings.ring(x, y, z, 5, COLORS.gold, 0.5);
  fx.rings.pillar(x, y, z, 1.2, 8, COLORS.gold, 0.6);
  fx.rings.ring(x, y, z, 8, [1.4, 1, 0.3], 0.7, 1);
  flatBurst(fx.glow, x, y + 0.3, z, n(24), 14, 0.5, 0.5, COLORS.gold, { drag: 3 });
  fx.lights.flash(x, y + 2, z, [1, 0.8, 0.3], 40, 0.35);
  kickFov(3.5);
  fx.post?.punch(0.03);
  if (offCooldown('eliteStop', 400)) hitstop(0.07);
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
  fx.glow.emit(x, y + 0.6, z, 0, 0.5, 0, 0.22, radius * 1.8, radius * 2.6, [2.6, 1.6, 0.6], { alpha: 0.9 });
  flatBurst(fx.glow, x, y + 0.2, z, n(18), radius * 5, 0.35, radius * 0.35, [2.4, 1.4, 0.5], { drag: 4 });
  fx.rings.ring(x, y, z, radius * 1.3, color, 0.4);
  fx.decals.add('scorch', x, y, z, radius * 0.9, [0.08, 0.06, 0.06], 6, 0.7);
  fx.lights.flash(x, y + 1.5, z, [1, 0.6, 0.25], 45, 0.3, radius * 4);
  fx.post?.chroma(0.025);
  if (radius > 2.5) {
    fx.post?.punch(Math.min(0.05, radius * 0.01));
    kickFov(Math.min(6, radius * 1.3));
  }
  addShake(0.25);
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
  fx.post?.punch(0.04);
  kickFov(5);
  addShake(0.2);
}

export function gemSparkle(x, y, z, color) {
  fx.glow.emit(x + rnd(0.3), y + rnd(0.3), z + rnd(0.3), 0, 0.6, 0, 0.5, 0.35, 0, color, { flags: F_TWINKLE });
}

export function gemTrail(x, y, z, color) {
  fx.glow.emit(x, y, z, 0, 0, 0, 0.25, 0.3, 0, color);
}

export function gemCollect(x, y, z, color) {
  fx.glow.emit(x, y, z, 0, 0.5, 0, 0.14, 1.4, 0.3, color);
  sphereBurst(fx.glow, x, y, z, n(3), 3, 0.25, 0.25, color, { drag: 4 });
}

export function healBurst(x, y, z) {
  if (takeBudget('healRing', 1)) fx.rings.ring(x, y, z, 2.2, COLORS.green, 0.45);
  for (let i = 0; i < n(10); i++) {
    fx.glow.emit(x + rnd(0.7), y + 0.2 + Math.random() * 0.8, z + rnd(0.7), 0, 2 + Math.random() * 2, 0, 0.8, 0.4, 0.1, COLORS.green, { drag: 1, flags: F_TWINKLE });
  }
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
  fx.post?.punch(0.02);
  addShake(0.35);
}

// Faint body-shaped glow column left behind when running fast; strength 0..1.
export function speedGhost(x, y, z, strength) {
  const c = [0.35 * strength, 0.9 * strength, 1.4 * strength];
  for (const h of [0.35, 0.9, 1.45]) fx.glow.emit(x + rnd(0.1), y + h, z + rnd(0.1), 0, 0, 0, 0.28, 0.9, 0.3, c, { alpha: 0.5 });
}

export function landing(x, y, z, impact) {
  dust(x, y, z, Math.round(4 + impact * 6), 0.6 + impact * 0.5);
  if (impact < 0.5) return;
  fx.rings.ring(x, y, z, 2 + impact * 1.5, [0.8, 0.7, 0.55], 0.3, 0.4);
  addShakeSmall(0.05 * impact);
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

// Jagged bolt between two points, an occasional side fork, and an impact flash at the end.
export function lightning(x0, y0, z0, x1, y1, z1, color = COLORS.cyan, width = 0.22, life = 0.18) {
  const len = Math.hypot(x1 - x0, y1 - y0, z1 - z0), jit = Math.min(1.2, len * 0.12);
  const pts = jaggedPoints(x0, y0, z0, x1, y1, z1, 10, jit);
  fx.ribbons.bolt(pts, color, width, life);
  fx.ribbons.bolt(pts, [2.2, 2.2, 2.4], width * 0.35, life * 0.8);
  if (len > 3 && takeBudget('fork', 3)) lightningFork(pts, color, width, life, len);
  sphereBurst(fx.glow, x1, y1, z1, n(5), 5, 0.2, 0.4, color, { drag: 4 });
  fx.glow.emit(x1, y1, z1, 0, 0, 0, 0.1, 1.6, 0.4, [2.2, 2.2, 2.4]);
}

function lightningFork(pts, color, width, life, len) {
  const i = 3 + Math.floor(Math.random() * 4), x = pts[i * 3], y = pts[i * 3 + 1], z = pts[i * 3 + 2], reach = len * 0.3;
  const fork = jaggedPoints(x, y, z, x + rnd(reach), y + rnd(reach * 0.5) - 0.5, z + rnd(reach), 6, 0.5);
  fx.ribbons.bolt(fork, color, width * 0.55, life * 0.8);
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
  fx.post?.punch(0.04);
  kickFov(4.5);
  addShake(0.6);
}
