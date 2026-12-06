import { takeBudget } from './budget.js';
import { flatBurst, rnd, sphereBurst, TAU } from './emit.js';
import { after, fx, n } from './index.js';
import { COLORS, dust } from './presets.js';
import { kickFov } from './punch.js';
import { addShake } from './shake.js';
import { F_TWINKLE } from './sprites.js';
import { elasticOut } from './ease.js';

const BONE_WARM = [0.9, 0.8, 0.6];
const DIRT = [0.45, 0.33, 0.22];

function dustSkirt(x, y, z, r) {
  for (let i = 0; i < n(18); i++) {
    const a = i / 18 * TAU + rnd(0.2);
    fx.smoke.emit(x + Math.cos(a) * 0.8, y + 0.2, z + Math.sin(a) * 0.8, Math.cos(a) * r * 2.4, 0.6, Math.sin(a) * r * 2.4, 0.5, 0.7, 1.9, [0.6, 0.52, 0.42], { alpha: 0.55, drag: 4 });
  }
}

function evoShockwave(x, y, z, r) {
  after(0.12, () => fx.rings.ring(x, y, z, r * 1.15, COLORS.gold, 0.5));
  for (let i = 0; i < n(20); i++) {
    const a = Math.random() * TAU, d = r * (0.3 + Math.random() * 0.7);
    fx.glow.emit(x + Math.cos(a) * d, y + 0.3, z + Math.sin(a) * d, 0, 4 + Math.random() * 5, 0, 0.7, 0.45, 0, COLORS.gold, { drag: 1.5, flags: F_TWINKLE });
  }
  fx.decals.add('crack', x, y, z, r * 0.8, [0.35, 0.22, 0.05], 5, 0.7);
}

function shockwaveRings(x, y, z, r, color) {
  fx.rings.ring(x, y, z, r, color, 0.35);
  after(0.07, () => fx.rings.ring(x, y, z, r * 0.8, [0.9, 0.75, 0.5], 0.45));
  fx.decals.add('crack', x, y, z, r * 0.55, [0.1, 0.08, 0.06], 4, 0.6);
}

function shockwaveDebris(x, y, z, r, color) {
  dustSkirt(x, y, z, r);
  flatBurst(fx.glow, x, y + 0.3, z, n(24), r * 3.4, 0.3, 0.35, color, { drag: 4 });
  for (let i = 0; i < n(8); i++) fx.chunks.emit(x + rnd(r * 0.4), y + 0.3, z + rnd(r * 0.4), rnd(4), 4 + Math.random() * 4, rnd(4), 1, 0.16, DIRT);
}

export function shockwave(x, y, z, r, evo) {
  const color = evo ? COLORS.gold : COLORS.white;
  shockwaveRings(x, y, z, r, color);
  shockwaveDebris(x, y, z, r, color);
  fx.lights.flash(x, y + 1.5, z, [1, 0.9, 0.7], 35, 0.2, r * 3);
  if (evo) evoShockwave(x, y, z, r);
  kickFov(1 + r * 0.25);
  addShake(0.06 + r * 0.012);
}

export function auraPulse(x, y, z, r, color) {
  for (let i = 0; i < n(16); i++) {
    const a = i / 16 * TAU + rnd(0.2);
    fx.glow.emit(x + Math.cos(a) * r, y, z + Math.sin(a) * r, -Math.cos(a) * r * 1.4, 1.2, -Math.sin(a) * r * 1.4, 0.45, 0.4, 0, color, { drag: 2.2 });
  }
}

export function spikeWarn(x, y, z, life) {
  fx.glow.emit(x, y + 0.15, z, 0, 0, 0, life, 1.6, 0.6, [1.4, 1, 0.5], { alpha: 0.7 });
}

export function spikeErupt(x, y, z) {
  dust(x, y, z, 5, 0.8);
  sphereBurst(fx.glow, x, y + 0.6, z, n(6), 5, 0.25, 0.3, BONE_WARM, { drag: 4, up: 3 });
  fx.glow.emit(x, y + 0.5, z, 0, 0, 0, 0.12, 2, 0.6, [2, 1.8, 1.4]);
  if (takeBudget('spikeRing', 4)) fx.rings.ring(x, y, z, 2, BONE_WARM, 0.25, 0.4);
  for (let i = 0; i < n(6); i++) fx.chunks.emit(x, y + 0.3, z, rnd(3), 5 + Math.random() * 5, rnd(3), 1, 0.15, DIRT);
}

export function bombMarker(x, y, z, radius, life) {
  fx.rings.start('rune', x, y + 0.15, z, [2, 0.8, 0.25], life, { r0: radius * 1.4, r1: radius * 0.7, spin: 3, alpha: 0.8 });
}

export function bombFuse(x, y, z) {
  fx.glow.emit(x, y + 0.5, z, rnd(1.5), 1 + Math.random() * 2, rnd(1.5), 0.3, 0.35, 0, [2.4, 1.6, 0.5], { flags: F_TWINKLE, drag: 2 });
  fx.smoke.emit(x, y, z, 0, 0.4, 0, 0.6, 0.35, 0.9, [0.3, 0.28, 0.28], { alpha: 0.55 });
}

export const spikeRise = p => Math.max(0.01, elasticOut(Math.min(1, p)));
