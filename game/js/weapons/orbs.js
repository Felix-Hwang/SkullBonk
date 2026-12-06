import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { COLORS } from '../fx/presets.js';
import { InstancedModel } from '../instancing.js';
import { eachInRadius, lv } from './targeting.js';

const MAX = 24, COUNT = [2, 3, 4, 5, 6], DMG = [9, 11, 13, 15, 18], SHIELD_TIME = 10;
const GREEN = [0.5, 2.2, 1.2];

export const orbs = {
  id: 'orbs', name: '수호 해골', icon: '💀',
  desc: l => ['몸 주위를 도는 해골을 소환합니다', '해골 +1', '해골 +1, 피해 증가', '해골 +1', '해골 +1, 피해 증가'][l - 1],
  evo: { name: '해골 군단', item: 'shield', desc: '해골 궤도가 두 겹이 되고, 10초마다 피격을 1회 막는 보호막' },
  create({ scene, model, enemies, boss, S, U }) {
    const mesh = new InstancedModel(model('guard_skull'), MAX, scene);
    const trails = [];
    let tick = 0, shieldT = 0;

    const layout = w => {
      const n = lv(COUNT, w.lv) + U.amount, list = [];
      const ring = (count, radius, speed) => {
        for (let i = 0; i < count; i++) {
          const a = S.t * speed + i / count * Math.PI * 2;
          list.push([S.x + Math.cos(a) * radius, S.y + 1.2, S.z + Math.sin(a) * radius, a]);
        }
      };
      ring(n, 3 * U.area, 2.6);
      if (w.evo) ring(n, 5 * U.area, -1.8);
      return list.slice(0, MAX);
    };

    return {
      clear() { tick = 0; shieldT = 0; trails.length = 0; mesh.commit(0); },
      update(dt, w) {
        if (w.evo && S.shield < 1 && (shieldT += dt) > SHIELD_TIME) { S.shield = 1; shieldT = 0; }
        if ((tick -= dt) > 0) return;
        tick = 0.3 / U.rate;
        const dmg = lv(DMG, w.lv);
        for (const [ox, , oz] of layout(w)) {
          eachInRadius(enemies, ox, oz, 1.1 * U.area, k => hitEnemy(enemies, k, dmg, { src: 'orbs', fx: GREEN, fromX: S.x, fromZ: S.z, noNumber: true }));
          if (boss.on && Math.hypot(boss.x - ox, boss.z - oz) < 1.8) hitBoss(boss, dmg, 'orbs', GREEN);
        }
      },
      sync(dt, time, w) {
        const list = layout(w);
        while (trails.length < list.length) trails.push(fx.ribbons.trail(GREEN, 0.22));
        list.forEach(([x, y, z, a], i) => {
          mesh.set(i, x, y, z, -a, U.area);
          fx.ribbons.push(trails[i], x, y, z);
          if (Math.random() < 0.15) fx.glow.emit(x, y, z, 0, 0.8, 0, 0.4, 0.35, 0, COLORS.green);
        });
        mesh.commit(list.length);
      },
    };
  },
};
