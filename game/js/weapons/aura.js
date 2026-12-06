import * as THREE from 'three';
import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { fxTexture } from '../fx/textures.js';
import { eachInRadius, lv } from './targeting.js';

const RADIUS = [2.5, 3, 3.5, 4, 4.5], DMG = [5, 7, 9, 11, 14], TICK = 0.5;
const PURPLE = [1.3, 0.5, 2.2];

export const aura = {
  id: 'aura', name: '묘지 오라', icon: '🔮',
  desc: l => ['주변 적에게 지속 피해를 주고 느리게 합니다', '범위와 피해 증가', '범위와 피해 증가', '범위와 피해 증가', '범위와 피해 증가'][l - 1],
  create({ scene, enemies, boss, S, U, map }) {
    const rune = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
      map: fxTexture('rune'), color: new THREE.Color(0.8, 0.35, 1.3), transparent: true, opacity: 0.8,
      blending: THREE.AdditiveBlending, depthWrite: false,
    }));
    rune.visible = false;
    rune.renderOrder = 2;
    scene.add(rune);
    let tick = 0;
    const radius = w => lv(RADIUS, w.lv) * U.area;

    return {
      clear() { tick = 0; rune.visible = false; },
      update(dt, w) {
        const r = radius(w);
        eachInRadius(enemies, S.x, S.z, r, k => { enemies.slow[k] = 0.3; });
        if ((tick -= dt) > 0) return;
        tick = TICK / U.rate;
        const dmg = lv(DMG, w.lv);
        eachInRadius(enemies, S.x, S.z, r, k => hitEnemy(enemies, k, dmg, { src: 'aura', fx: PURPLE, knock: 0, noNumber: true }));
        if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < r + 1) hitBoss(boss, dmg, 'aura', PURPLE);
      },
      sync(dt, time, w) {
        const r = radius(w);
        rune.visible = true;
        rune.position.set(S.x, map.groundAt(S.x, S.z) + 0.12, S.z);
        rune.scale.setScalar(r);
        rune.rotation.y = time * 0.8;
        rune.material.opacity = 0.55 + 0.2 * Math.sin(time * 3);
        if (dt > 0 && Math.random() < 0.6) {
          const a = Math.random() * Math.PI * 2, d = Math.random() * r;
          fx.glow.emit(S.x + Math.cos(a) * d, rune.position.y + 0.1, S.z + Math.sin(a) * d, 0, 1.5 + Math.random(), 0, 0.9, 0.35, 0, PURPLE);
        }
      },
    };
  },
};
