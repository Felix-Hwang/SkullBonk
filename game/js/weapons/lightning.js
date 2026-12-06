import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { COLORS, lightning as boltFx } from '../fx/presets.js';
import { lv, nearestEnemy } from './targeting.js';

const CHAINS = [3, 4, 5, 6, 7], DMG = [16, 20, 24, 28, 34], COOLDOWN = 1.4, FIRST_RANGE = 14, JUMP_RANGE = 6;

export const lightning = {
  id: 'lightning', name: '연쇄 번개', icon: '⚡',
  desc: l => ['적 사이를 튕기는 번개를 날립니다', '튕김 +1', '튕김 +1, 피해 증가', '튕김 +1', '튕김 +1, 피해 증가'][l - 1],
  evo: { name: '폭풍 사슬', item: 'frost', desc: '튕김 +3, 맞은 적을 얼립니다' },
  create({ enemies, boss, S, U }) {
    let timer = 0.8;
    return {
      clear() { timer = 0.8; },
      update(dt, w) {
        if ((timer -= dt) > 0) return;
        timer = COOLDOWN / U.rate;
        const dmg = lv(DMG, w.lv), chains = lv(CHAINS, w.lv) + U.amount + (w.evo ? 3 : 0);
        const color = w.evo ? [0.8, 1.6, 2.6] : COLORS.cyan;
        let x = S.x, y = S.y + 1.6, z = S.z;
        const hit = new Set();
        let k = nearestEnemy(enemies, x, z, FIRST_RANGE);
        if (k === -1 && boss.on && Math.hypot(boss.x - x, boss.z - z) < FIRST_RANGE) {
          boltFx(x, y, z, boss.x, boss.y + 3, boss.z, color, 0.3);
          hitBoss(boss, dmg * 2, 'lightning', color);
          return;
        }
        if (k !== -1) fx.lights.flash(enemies.x[k], enemies.y[k] + 2, enemies.z[k], [0.5, 0.8, 1], 35, 0.15, 14);
        for (let i = 0; i < chains && k !== -1; i++) {
          const tx = enemies.x[k], ty = enemies.y[k] + 1 * enemies.scale[k], tz = enemies.z[k];
          boltFx(x, y, z, tx, ty, tz, color, 0.24);
          hitEnemy(enemies, k, dmg, { src: 'lightning', fx: color, knock: 0.4, fromX: x, fromZ: z });
          enemies.shock[k] = 0.35;
          if (w.evo) enemies.freeze[k] = 0.6;
          hit.add(k);
          x = tx; y = ty; z = tz;
          k = nearestEnemy(enemies, x, z, JUMP_RANGE, hit);
        }
      },
      sync() {},
    };
  },
};
