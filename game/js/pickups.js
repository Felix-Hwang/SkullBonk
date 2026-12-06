import { InstancedModel } from './instancing.js';
import { gemCollect, gemMerge, gemSparkle, gemTrail } from './fx/presets.js';
import { elasticOut, wobble } from './fx/ease.js';
import { withRim } from './fx/toon.js';

const GMAX = 2000, MEAT_MAX = 16, MEAT_HEAL = 25, MAGNET_MAX = 4;
const MERGE_EVERY = 1.5, MERGE_CELL = 2.5, MERGE_MIN = 3;
const SMALL_GLOW = [0.5, 1.6, 2.2], BIG_GLOW = [1.4, 0.6, 2.2], RIM = [1.0, 0.95, 0.85];

const POP_TIME = 0.3, SETTLED = 9;

const gemScale = v => 1 + Math.min(1.2, Math.log2(v) * 0.18);
const popScale = age => elasticOut(Math.min(1, age / POP_TIME));

function rimAll(root) {
  const mats = new Set();
  root.traverse(o => { if (o.isMesh) mats.add(o.material); });
  mats.forEach(m => withRim(m, RIM, 0.5));
}

export function createPickups(scene, pickupsScene) {
  rimAll(pickupsScene);
  const node = name => pickupsScene.getObjectByName(name);
  const small = new InstancedModel(node('gem_small'), GMAX, scene);
  const big = new InstancedModel(node('gem_big'), GMAX, scene);
  const meatModel = new InstancedModel(node('heal_meat'), MEAT_MAX, scene);
  const magnetModel = new InstancedModel(node('guard_skull'), MAGNET_MAX, scene);
  const f = () => new Float32Array(GMAX);
  const gx = f(), gz = f(), gy = f(), vx = f(), vy = f(), vz = f(), age = f(), landT = f();
  const gv = new Uint8Array(GMAX), gfly = new Uint8Array(GMAX), air = new Uint8Array(GMAX);
  const meat = [], magnets = [];
  let count = 0, vacuum = 0, mergeT = MERGE_EVERY;
  const cells = new Map();

  const P = { onGem: null, onMagnet: null };

  P.clear = () => { count = 0; meat.length = 0; magnets.length = 0; vacuum = 0; mergeT = MERGE_EVERY; };

  // Gems pop out in a small arc before settling.
  P.dropGem = (S, x, z, value, groundAt, pop = 1) => {
    if (count >= GMAX) { S.xp += value; return; }
    const k = count++, a = Math.random() * 6.283, v = (1.5 + Math.random() * 2.5) * pop;
    gx[k] = x; gz[k] = z; gy[k] = groundAt(x, z) + 0.8;
    vx[k] = Math.cos(a) * v; vz[k] = Math.sin(a) * v; vy[k] = (5 + Math.random() * 3) * Math.min(1.6, pop);
    gv[k] = value; gfly[k] = vacuum > 0 ? 1 : 0; air[k] = 1; age[k] = 0; landT[k] = SETTLED;
  };

  P.dropMeat = (x, z, groundAt) => { if (meat.length < MEAT_MAX) meat.push({ x, z, y: groundAt(x, z) + 0.4, born: -1 }); };
  P.dropMagnet = (x, z, groundAt) => { if (magnets.length < MAGNET_MAX) magnets.push({ x, z, y: groundAt(x, z) + 0.6, born: -1 }); };
  P.vacuumAll = () => { vacuum = 3; gfly.fill(1, 0, count); };

  const remove = k => {
    const L = --count;
    for (const a of [gx, gz, gy, vx, vy, vz, gv, gfly, air, age, landT]) a[k] = a[L];
  };

  const collectGems = (dt, S, U, groundAt) => {
    vacuum = Math.max(0, vacuum - dt);
    for (let k = 0; k < count; k++) {
      age[k] += dt; landT[k] += dt;
      if (air[k]) {
        vy[k] -= 22 * dt;
        gx[k] += vx[k] * dt; gz[k] += vz[k] * dt; gy[k] += vy[k] * dt;
        const g = groundAt(gx[k], gz[k]) + 0.5;
        if (gy[k] <= g) { gy[k] = g; air[k] = 0; landT[k] = 0; }
        if (!gfly[k]) continue;
      }
      const dx = S.x - gx[k], dz = S.z - gz[k], d = Math.hypot(dx, dz);
      if (d < U.magnet) gfly[k] = 1;
      if (gfly[k]) {
        const speed = vacuum > 0 ? 34 : 16, step = Math.min(1, speed * dt / (d || 1));
        const swirl = vacuum > 0 ? 0.35 : 0;
        gx[k] += dx * step - dz * step * swirl; gz[k] += dz * step + dx * step * swirl;
        gy[k] += (S.y + 1 - gy[k]) * Math.min(1, dt * 8);
        air[k] = 0;
        if (Math.random() < 0.3) gemTrail(gx[k], gy[k], gz[k], gv[k] > 1 ? BIG_GLOW : SMALL_GLOW);
      }
      if (d < 0.8) {
        const color = gv[k] > 1 ? BIG_GLOW : SMALL_GLOW;
        S.xp += gv[k] * U.xpMul;
        gemCollect(S.x, S.y + 1, S.z, color);
        P.onGem?.();
        remove(k); k--;
      }
    }
  };

  // Resting gems far from the player that share a cell fuse into one bigger gem.
  const mergeGems = (dt, S, U) => {
    if ((mergeT -= dt) > 0) return;
    mergeT = MERGE_EVERY;
    cells.clear();
    const far = (U.magnet + 4) ** 2;
    for (let k = 0; k < count; k++) {
      if (air[k] || gfly[k] || (S.x - gx[k]) ** 2 + (S.z - gz[k]) ** 2 < far) continue;
      const key = Math.floor(gx[k] / MERGE_CELL) * 4096 + Math.floor(gz[k] / MERGE_CELL);
      (cells.get(key) ?? cells.set(key, []).get(key)).push(k);
    }
    const doomed = [];
    for (const list of cells.values()) {
      if (list.length < MERGE_MIN) continue;
      const keep = list[0];
      for (let i = 1; i < list.length && gv[keep] < 255; i++) {
        const k = list[i], take = Math.min(gv[k], 255 - gv[keep]);
        gv[keep] += take;
        if ((gv[k] -= take) === 0) doomed.push(k);
      }
      age[keep] = 0;
      gemMerge(gx[keep], gy[keep], gz[keep], BIG_GLOW);
    }
    doomed.sort((a, b) => b - a).forEach(remove);
  };

  const collectNear = (list, S, r, fn) => {
    for (let i = list.length - 1; i >= 0; i--) {
      if (Math.hypot(S.x - list[i].x, S.z - list[i].z) < r) { fn(list[i]); list.splice(i, 1); }
    }
  };

  P.update = (dt, S, U, groundAt) => {
    collectGems(dt, S, U, groundAt);
    mergeGems(dt, S, U);
    collectNear(meat, S, 1.1, () => { S.hp = Math.min(S.maxHp, S.hp + MEAT_HEAL); P.onHeal?.(MEAT_HEAL); });
    collectNear(magnets, S, 1.3, () => { P.vacuumAll(); P.onMagnet?.(); });
  };

  P.sync = time => {
    let ns = 0, nb = 0;
    for (let k = 0; k < count; k++) {
      const y = gy[k] + (air[k] ? 0 : Math.sin(time * 4 + k) * 0.12), ry = time * 2 + k;
      const w = landT[k] < 1 ? wobble(landT[k]) * 0.35 : 0, s = popScale(age[k]), sx = s * (1 + w * 0.6), sy = s * (1 - w);
      if (gv[k] > 1) { const g = gemScale(gv[k]); big.set(nb++, gx[k], y, gz[k], ry, sx * g, sy * g); }
      else small.set(ns++, gx[k], y, gz[k], ry, sx, sy);
    }
    small.commit(ns); big.commit(nb);
    for (let i = 0; i < 2 && count > 0; i++) {
      const k = Math.floor(Math.random() * count);
      if (!gfly[k]) gemSparkle(gx[k], gy[k], gz[k], gv[k] > 1 ? BIG_GLOW : SMALL_GLOW);
    }
    const pop = m => { if (m.born < 0) m.born = time; return popScale(time - m.born); };
    meat.forEach((m, i) => meatModel.set(i, m.x, m.y + Math.sin(time * 3 + i) * 0.1, m.z, time * 1.5, pop(m)));
    meatModel.commit(meat.length);
    magnets.forEach((m, i) => {
      magnetModel.set(i, m.x, m.y + Math.sin(time * 4 + i) * 0.2, m.z, time * 3, 1.5 * pop(m));
      if (Math.random() < 0.5) gemSparkle(m.x, m.y, m.z, [0.6, 2.2, 1]);
    });
    magnetModel.commit(magnets.length);
  };

  return P;
}
