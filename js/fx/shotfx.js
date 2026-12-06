import { takeBudget } from './budget.js';
import { fanBurst, rnd, sphereBurst } from './emit.js';
import { fx, n } from './index.js';
import { COLORS } from './presets.js';
import { F_TWINKLE } from './sprites.js';

const CORE = [2.2, 2.2, 2.4];

export function boneLaunch(x, y, z, angle) {
  fanBurst(fx.glow, x, y, z, angle, 0.5, n(5), 9, 0.2, 0.3, COLORS.white, { drag: 4 });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.1, 1.2, 0.3, CORE);
}

export function boneChips(x, y, z, vx, vz) {
  if (!takeBudget('chips', 5)) return;
  for (let i = 0; i < n(3); i++) fx.chunks.emit(x, y, z, vx * 0.15 + rnd(3), 3 + Math.random() * 3, vz * 0.15 + rnd(3), 0.8, 0.1, COLORS.bone);
}

export function orbSpark(x, y, z, color) {
  if (!takeBudget('orb', 6)) return;
  sphereBurst(fx.glow, x, y, z, n(3), 5, 0.2, 0.3, color, { drag: 4 });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.1, 1, 0.3, CORE);
}

export function boomerangGlint(x, y, z, color) {
  fx.glow.emit(x + rnd(0.3), y + rnd(0.2), z + rnd(0.3), 0, 0.3, 0, 0.22, 0.55, 0, color, { flags: F_TWINKLE });
}

export function boomerangCatch(x, y, z, color) {
  sphereBurst(fx.glow, x, y, z, n(8), 6, 0.3, 0.35, color, { drag: 4 });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.14, 2, 0.4, CORE);
}

export function lightningStrike(x, y, z, color) {
  if (!takeBudget('strike', 4)) return;
  const gy = fx.groundAt(x, z);
  fx.decals.add('scorch', x, gy, z, 0.9, [0.1, 0.08, 0.14], 2.5, 0.55);
  for (let i = 0; i < n(4); i++) fx.glow.emit(x + rnd(0.3), gy + 0.2, z + rnd(0.3), rnd(2), 4 + Math.random() * 3, rnd(2), 0.3, 0.3, 0, color, { grav: 10 });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.12, 2.2, 0.5, CORE);
}

export function lanceLaunch(x, y, z, angle, color) {
  fanBurst(fx.glow, x, y, z, angle, 0.35, n(8), 14, 0.25, 0.4, color, { drag: 4 });
  fx.glow.emit(x, y, z, 0, 0, 0, 0.12, 1.8, 0.4, CORE);
}

export function lanceEnd(x, y, z, color) {
  sphereBurst(fx.glow, x, y, z, n(10), 7, 0.4, 0.4, color, { drag: 3, flags: F_TWINKLE });
}
