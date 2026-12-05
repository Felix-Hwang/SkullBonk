import * as THREE from 'three';
import { createVatMaterial, createVatInstances } from '../../assets/js/vat.js';
import { writeTRS } from './instancing.js';

export const EMAX = 3000;
const TINTS = [[1, 1, 1], [1.25, 0.7, 0.55], [0.75, 0.75, 1.35]];   // normal, fast, brute
const CELL = 2;

export function createEnemies(vat, scene, half) {
  const size = half * 2, GW = size / CELL;
  const x = new Float32Array(EMAX), z = new Float32Array(EMAX), y = new Float32Array(EMAX);
  const hp = new Float32Array(EMAX), spd = new Float32Array(EMAX), scale = new Float32Array(EMAX);
  const flash = new Float32Array(EMAX), phase = new Float32Array(EMAX), atk = new Float32Array(EMAX);
  const type = new Uint8Array(EMAX);
  const cellHead = new Int32Array(GW * GW), nextIdx = new Int32Array(EMAX);

  const material = createVatMaterial(vat.texture);
  const mesh = createVatInstances(vat, material, EMAX);
  mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(EMAX * 3).fill(1), 3);
  mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
  mesh.count = 0;
  scene.add(mesh);
  const RUN = vat.meta.clips.Run, ATTACK = vat.meta.clips.Attack;
  const attackTime = ATTACK.frames / ATTACK.fps;

  const E = { count: 0, cap: 1000, x, z, y, hp, scale, type };

  const cellOf = (px, pz) => {
    const i = Math.min(GW - 1, Math.max(0, Math.floor((px + half) / CELL)));
    const j = Math.min(GW - 1, Math.max(0, Math.floor((pz + half) / CELL)));
    return j * GW + i;
  };

  E.clear = () => { E.count = 0; };

  E.spawn = (S, atx, atz, tp) => {
    if (E.count >= EMAX) return;
    const k = E.count++;
    let px = atx, pz = atz;
    if (px === undefined) {
      const a = Math.random() * 6.283, r = 30 + Math.random() * 10;
      px = S.x + Math.cos(a) * r; pz = S.z + Math.sin(a) * r;
    }
    const lim = half - 9;
    x[k] = Math.max(-lim, Math.min(lim, px)); z[k] = Math.max(-lim, Math.min(lim, pz));
    type[k] = tp ?? (S.t > 50 && Math.random() < 0.12 ? 1 : (S.t > 90 && Math.random() < 0.1 ? 2 : 0));
    const tier = 1 + S.t / 70;
    flash[k] = 0; atk[k] = -1; phase[k] = Math.random() * 2;
    if (type[k] === 0) { hp[k] = 14 * tier; spd[k] = 3.1 + Math.random() * 0.8; scale[k] = 0.85 + Math.random() * 0.2; }
    else if (type[k] === 1) { hp[k] = 9 * tier; spd[k] = 5.4; scale[k] = 0.7; }
    else { hp[k] = 60 * tier; spd[k] = 2.2; scale[k] = 1.5; }
  };

  E.spawnTick = (dt, S) => {
    S.spawnAcc += (1.6 + S.t * 0.07) * dt;
    while (S.spawnAcc >= 1) { S.spawnAcc--; if (E.count < E.cap) E.spawn(S); }
  };

  E.buildGrid = () => {
    cellHead.fill(-1);
    for (let k = 0; k < E.count; k++) { const c = cellOf(x[k], z[k]); nextIdx[k] = cellHead[c]; cellHead[c] = k; }
  };

  // Calls fn(k) for enemies in cells overlapping the circle; stop early by returning true.
  E.forNear = (px, pz, r, fn) => {
    const i0 = Math.max(0, Math.floor((px - r + half) / CELL)), i1 = Math.min(GW - 1, Math.floor((px + r + half) / CELL));
    const j0 = Math.max(0, Math.floor((pz - r + half) / CELL)), j1 = Math.min(GW - 1, Math.floor((pz + r + half) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++)
      for (let k = cellHead[j * GW + i]; k !== -1; k = nextIdx[k]) if (fn(k) === true) return;
  };

  E.hit = (k, dmg) => { hp[k] -= dmg; flash[k] = 0.09; return hp[k] <= 0; };

  E.update = (dt, S, groundAt, hurtPlayer) => {
    E.buildGrid();
    for (let k = 0; k < E.count; k++) {
      const dx = S.x - x[k], dz = S.z - z[k], d = Math.hypot(dx, dz) || 1;
      if (atk[k] >= 0 && S.t - atk[k] > attackTime) atk[k] = -1;
      if (atk[k] < 0 && d < 1.6 * scale[k] + 0.4) atk[k] = S.t;
      const speed = spd[k] * (atk[k] >= 0 ? 0.35 : 1);
      let mx = dx / d * speed, mz = dz / d * speed;
      const nb = nextIdx[k];
      if (nb !== -1) {
        const sx = x[k] - x[nb], sz = z[k] - z[nb], sd = sx * sx + sz * sz;
        if (sd < 0.5 && sd > 0.0001) { mx += sx / sd * 0.6; mz += sz / sd * 0.6; }
      }
      x[k] += mx * dt; z[k] += mz * dt;
      y[k] = groundAt(x[k], z[k]);
      if (d < 0.9 * scale[k] + 0.3 && Math.abs(y[k] - S.y) < 1.6) hurtPlayer(type[k] === 2 ? 14 : 7);
      if (flash[k] > 0) flash[k] -= dt;
    }
  };

  const copy = (to, from) => {
    for (const a of [x, z, y, hp, spd, scale, flash, phase, atk, type]) a[to] = a[from];
  };

  // Removes dead enemies, calling onDeath(x, z, type) for each.
  E.reap = onDeath => {
    for (let k = 0; k < E.count; k++) {
      if (hp[k] > 0) continue;
      onDeath(x[k], z[k], type[k]);
      copy(k, --E.count);
      k--;
    }
  };

  E.sync = (time, S) => {
    const im = mesh.instanceMatrix.array, ic = mesh.instanceColor.array;
    const an = mesh.geometry.attributes.vatAnim.array;
    for (let k = 0; k < E.count; k++) {
      writeTRS(im, k, x[k], y[k], z[k], Math.atan2(S.x - x[k], S.z - z[k]), scale[k]);
      const T = TINTS[type[k]], f = flash[k] > 0 ? 3 : 1, o = k * 3;
      ic[o] = T[0] * f; ic[o + 1] = T[1] * f; ic[o + 2] = T[2] * f;
      const clip = atk[k] >= 0 ? ATTACK : RUN;
      an[o] = clip.start; an[o + 1] = clip.frames; an[o + 2] = atk[k] >= 0 ? -atk[k] : phase[k];
    }
    mesh.count = E.count;
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor.needsUpdate = true;
    mesh.geometry.attributes.vatAnim.needsUpdate = true;
    material.userData.vat.vatTime.value = time;
  };

  return E;
}
