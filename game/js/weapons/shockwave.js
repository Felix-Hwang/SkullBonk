import { hitBoss, hitEnemy } from '../combat.js';
import { COLORS, shockwave as waveFx } from '../fx/presets.js';
import { addShake } from '../fx/shake.js';
import { eachInRadius, lv } from './targeting.js';

const RADIUS = [4, 5, 6, 7, 8], DMG = [14, 20, 26, 32, 40], COOLDOWN = [3, 2.8, 2.6, 2.4, 2.2];

export const shockwave = {
  id: 'shockwave', name: '충격파', icon: '💥',
  desc: l => ['주기적으로 주변에 충격파를 내뿜습니다', '범위와 피해 증가', '범위와 피해 증가', '범위와 피해 증가', '범위와 피해 증가'][l - 1],
  evo: { name: '대지 강타', item: 'hammer', desc: '거대한 충격파가 적을 기절시킵니다' },
  create({ enemies, boss, S, U, map }) {
    let timer = 1;
    return {
      clear() { timer = 1; },
      update(dt, w) {
        if ((timer -= dt) > 0) return;
        timer = lv(COOLDOWN, w.lv) / U.rate;
        const r = lv(RADIUS, w.lv) * U.area * (w.evo ? 1.5 : 1), dmg = lv(DMG, w.lv);
        eachInRadius(enemies, S.x, S.z, r, k => {
          hitEnemy(enemies, k, dmg, { src: 'shockwave', fx: COLORS.white, knock: 2.2 });
          if (w.evo) enemies.shock[k] = 1;
        });
        if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < r) hitBoss(boss, dmg, 'shockwave', COLORS.white);
        waveFx(S.x, map.groundAt(S.x, S.z), S.z, r, w.evo ? COLORS.gold : COLORS.white);
        if (w.evo) addShake(0.3);
      },
      sync() {},
    };
  },
};
