import * as THREE from 'three';
import { InstancedModel } from './instancing.js';
import { dmgNum } from './hud.js';

const PMAX = 600;

function createBoneThrow(scene, model, enemies, boss) {
  const px = new Float32Array(PMAX), py = new Float32Array(PMAX), pz = new Float32Array(PMAX);
  const vx = new Float32Array(PMAX), vz = new Float32Array(PMAX), life = new Float32Array(PMAX);
  const pierce = new Int16Array(PMAX), lastHit = new Int32Array(PMAX);
  const mesh = new InstancedModel(model, PMAX, scene);
  let count = 0, fireT = 0;

  const nearestTarget = S => {
    let best = -1, bd = 22 * 22;
    enemies.forNear(S.x, S.z, 22, k => {
      const dx = enemies.x[k] - S.x, dz = enemies.z[k] - S.z, dd = dx * dx + dz * dz;
      if (dd < bd) { bd = dd; best = k; }
    });
    if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < 20 && (best === -1 || Math.random() < 0.5)) return [boss.x, boss.z];
    return best === -1 ? null : [enemies.x[best], enemies.z[best]];
  };

  const fire = (S, U, base) => {
    for (let n = 0; n < U.count && count < PMAX; n++) {
      const a = base + (n - (U.count - 1) / 2) * 0.16, k = count++;
      px[k] = S.x; pz[k] = S.z; py[k] = S.y + 1.5;
      vx[k] = Math.sin(a) * 24; vz[k] = Math.cos(a) * 24;
      life[k] = 1.1; pierce[k] = U.pierce; lastHit[k] = -1;
    }
  };

  const remove = k => {
    const L = --count;
    for (const a of [px, py, pz, vx, vz, life, pierce, lastHit]) a[k] = a[L];
  };

  const step = (dt, U, groundAt) => {
    for (let k = 0; k < count; k++) {
      px[k] += vx[k] * dt; pz[k] += vz[k] * dt; life[k] -= dt;
      py[k] += (groundAt(px[k], pz[k]) + 0.9 - py[k]) * Math.min(1, dt * 6);
      let done = false;
      enemies.forNear(px[k], pz[k], 1.2, e => {
        const dx = enemies.x[e] - px[k], dz = enemies.z[e] - pz[k];
        if (e === lastHit[k] || dx * dx + dz * dz >= 0.8 * enemies.scale[e] || enemies.hp[e] <= 0) return;
        const dead = enemies.hit(e, U.dmg);
        dmgNum(enemies.x[e], enemies.y[e] + 1.6 * enemies.scale[e], enemies.z[e], U.dmg);
        if (dead) enemies.hp[e] = 0;
        lastHit[k] = e;
        if (pierce[k]-- <= 0) done = true;
        return true;
      });
      if (!done && boss.on && Math.hypot(boss.x - px[k], boss.z - pz[k]) < 1.8) {
        boss.damage(U.dmg);
        dmgNum(boss.x, boss.y + 3.6, boss.z, U.dmg, '#f2b84b', true);
        done = true;
      }
      if (done || life[k] <= 0) { remove(k); k--; }
    }
  };

  return {
    clear() { count = 0; fireT = 0; },
    // Returns the throw angle when a volley was fired this frame, else null.
    update(dt, S, U, groundAt) {
      let thrown = null;
      fireT -= dt;
      if (fireT <= 0) {
        fireT = 0.95 / U.rate;
        const target = nearestTarget(S);
        if (target) { thrown = Math.atan2(target[0] - S.x, target[1] - S.z); fire(S, U, thrown); }
      }
      step(dt, U, groundAt);
      return thrown;
    },
    sync(time) {
      for (let k = 0; k < count; k++) mesh.set(k, px[k], py[k], pz[k], time * 18 + k);
      mesh.commit(count);
    },
  };
}

function createShockwave(scene, enemies, boss) {
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 32),
    new THREE.MeshBasicMaterial({ color: 0xfff1d6, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
  ring.rotation.x = -Math.PI / 2;
  scene.add(ring);
  let timer = 0, show = 0, radius = 1;

  return {
    clear() { timer = 0; show = 0; },
    update(dt, S, U) {
      if (!U.wave) return;
      if ((timer -= dt) > 0) return;
      timer = 3.0;
      radius = 4 + U.wave * 1.2;
      const dmg = 12 + U.wave * 8;
      enemies.forNear(S.x, S.z, radius, e => {
        const dx = enemies.x[e] - S.x, dz = enemies.z[e] - S.z;
        if (dx * dx + dz * dz >= radius * radius) return;
        if (enemies.hit(e, dmg)) enemies.hp[e] = 0;
        dmgNum(enemies.x[e], enemies.y[e] + 1.6, enemies.z[e], dmg);
        const d = Math.hypot(dx, dz) || 1;
        enemies.x[e] += dx / d * 1.5; enemies.z[e] += dz / d * 1.5;
      });
      if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < radius) boss.damage(dmg);
      show = 0.35;
    },
    sync(dt, S, groundAt) {
      if (show <= 0) { ring.material.opacity = 0; return; }
      show -= dt;
      const p = 1 - show / 0.35;
      ring.scale.setScalar(radius * p);
      ring.position.set(S.x, groundAt(S.x, S.z) + 0.15, S.z);
      ring.material.opacity = 0.8 * (1 - p);
    },
  };
}

function createOrbs(scene, model, enemies, boss) {
  const mesh = new InstancedModel(model, 8, scene);
  let tick = 0;
  const pos = (S, U, n) => {
    const a = S.t * 2.6 + n / U.orbs * 6.283;
    return [S.x + Math.cos(a) * 3, S.y + 1.2, S.z + Math.sin(a) * 3, a];
  };
  return {
    clear() { tick = 0; },
    update(dt, S, U) {
      if (!U.orbs || (tick -= dt) > 0) return;
      tick = 0.3;
      const dmg = 9 + U.orbs * 2;
      for (let n = 0; n < U.orbs; n++) {
        const [ox, , oz] = pos(S, U, n);
        enemies.forNear(ox, oz, 1.2, e => {
          const dx = enemies.x[e] - ox, dz = enemies.z[e] - oz;
          if (dx * dx + dz * dz < 1.1 && enemies.hit(e, dmg)) enemies.hp[e] = 0;
        });
        if (boss.on && Math.hypot(boss.x - ox, boss.z - oz) < 1.8) boss.damage(dmg);
      }
    },
    sync(S, U) {
      for (let n = 0; n < U.orbs; n++) {
        const [ox, oy, oz, a] = pos(S, U, n);
        mesh.set(n, ox, oy, oz, -a);
      }
      mesh.commit(U.orbs);
    },
  };
}

export function createWeapons(scene, pickupsScene, enemies, boss) {
  const bones = createBoneThrow(scene, pickupsScene.getObjectByName('bone'), enemies, boss);
  const wave = createShockwave(scene, enemies, boss);
  const orbs = createOrbs(scene, pickupsScene.getObjectByName('guard_skull'), enemies, boss);
  return {
    clear() { bones.clear(); wave.clear(); orbs.clear(); },
    update(dt, S, U, groundAt) {
      const thrown = bones.update(dt, S, U, groundAt);
      wave.update(dt, S, U);
      orbs.update(dt, S, U);
      return thrown;
    },
    sync(dt, time, S, U, groundAt) {
      bones.sync(time);
      wave.sync(dt, S, groundAt);
      orbs.sync(S, U);
    },
  };
}
