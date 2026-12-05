import { InstancedModel } from './instancing.js';

const GMAX = 2000, MEAT_MAX = 16, MEAT_HEAL = 25;

export function createPickups(scene, pickupsScene) {
  const small = new InstancedModel(pickupsScene.getObjectByName('gem_small'), GMAX, scene);
  const big = new InstancedModel(pickupsScene.getObjectByName('gem_big'), GMAX, scene);
  const meatModel = new InstancedModel(pickupsScene.getObjectByName('heal_meat'), MEAT_MAX, scene);
  const gx = new Float32Array(GMAX), gz = new Float32Array(GMAX), gy = new Float32Array(GMAX);
  const gv = new Uint8Array(GMAX), gfly = new Uint8Array(GMAX);
  const meat = [];
  let count = 0;

  const P = {};

  P.clear = () => { count = 0; meat.length = 0; };

  P.dropGem = (S, x, z, value, groundAt) => {
    if (count >= GMAX) { S.xp += value; return; }
    const k = count++;
    gx[k] = x + (Math.random() - 0.5) * 0.6;
    gz[k] = z + (Math.random() - 0.5) * 0.6;
    gy[k] = groundAt(gx[k], gz[k]) + 0.5;
    gv[k] = value; gfly[k] = 0;
  };

  P.dropMeat = (x, z, groundAt) => {
    if (meat.length < MEAT_MAX) meat.push({ x, z, y: groundAt(x, z) + 0.4 });
  };

  const collectGems = (dt, S, U) => {
    for (let k = 0; k < count; k++) {
      const dx = S.x - gx[k], dz = S.z - gz[k], d = Math.hypot(dx, dz);
      if (d < U.magnet) gfly[k] = 1;
      if (gfly[k]) {
        const step = Math.min(1, 16 * dt / (d || 1));
        gx[k] += dx * step; gz[k] += dz * step;
        gy[k] += (S.y + 1 - gy[k]) * Math.min(1, dt * 8);
      }
      if (d < 0.8) {
        S.xp += gv[k];
        const L = --count;
        gx[k] = gx[L]; gz[k] = gz[L]; gy[k] = gy[L]; gv[k] = gv[L]; gfly[k] = gfly[L];
        k--;
      }
    }
  };

  const collectMeat = S => {
    for (let i = meat.length - 1; i >= 0; i--) {
      if (Math.hypot(S.x - meat[i].x, S.z - meat[i].z) < 1.1) {
        S.hp = Math.min(S.maxHp, S.hp + MEAT_HEAL);
        meat.splice(i, 1);
      }
    }
  };

  P.update = (dt, S, U) => { collectGems(dt, S, U); collectMeat(S); };

  P.sync = time => {
    let ns = 0, nb = 0;
    for (let k = 0; k < count; k++) {
      const y = gy[k] + Math.sin(time * 4 + k) * 0.12, ry = time * 2 + k;
      if (gv[k] > 1) big.set(nb++, gx[k], y, gz[k], ry); else small.set(ns++, gx[k], y, gz[k], ry);
    }
    small.commit(ns); big.commit(nb);
    meat.forEach((m, i) => meatModel.set(i, m.x, m.y + Math.sin(time * 3 + i) * 0.1, m.z, time * 1.5));
    meatModel.commit(meat.length);
  };

  return P;
}
