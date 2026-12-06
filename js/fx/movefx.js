import { rnd, sphereBurst } from './emit.js';
import { fx, n } from './index.js';
import { COLORS, dust } from './presets.js';

const DUST = [0.55, 0.47, 0.38];

export function footstep(x, y, z) {
  dust(x, y, z, 2, 0.45, DUST);
}

export function jumpPuff(x, y, z) {
  dust(x, y, z, 6, 0.7, DUST);
}

export function airJump(x, y, z) {
  fx.rings.ring(x, y + 0.2, z, 1.8, [0.6, 1.2, 1.8], 0.3, 0.3);
  sphereBurst(fx.glow, x, y + 0.2, z, n(6), 4, 0.3, 0.3, COLORS.cyan, { drag: 4, up: -1 });
  for (let i = 0; i < n(3); i++) fx.glow.emit(x + rnd(0.4), y + 0.1, z + rnd(0.4), rnd(1), -1, rnd(1), 0.3, 0.3, 0, COLORS.white);
}
