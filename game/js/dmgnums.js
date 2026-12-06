import * as THREE from 'three';

// Floating damage numbers: a DOM pool, capped per frame by the budget except for forced ones.
const POOL = 60, LIFE = 0.75;
const pool = [];
let next = 0, budget = 0;

export function initDmgNums(container) {
  for (let i = 0; i < POOL; i++) {
    const el = document.createElement('div');
    el.className = 'dmg px o';
    el.style.display = 'none';
    container.appendChild(el);
    pool.push({ el, t: 0, x: 0, y: 0, z: 0, vx: 0 });
  }
}

export function resetDmgBudget() { budget = 10; }

// kind: 'n' normal, 'crit', 'boss', 'heal', 'hurt'
export function dmgNum(x, y, z, value, kind = 'n', force = false) {
  if (!pool.length) return;
  if (!force && kind !== 'crit') { if (budget <= 0) return; budget--; }
  const d = pool[next++ % POOL];
  Object.assign(d, { t: LIFE, x, y, z, vx: (Math.random() - 0.5) * 1.2 });
  const v = Math.round(value);
  d.el.textContent = kind === 'crit' ? v + '!' : kind === 'heal' ? '+' + v : v;
  d.el.className = 'dmg px o k-' + kind;
  d.el.style.fontSize = Math.round((kind === 'crit' ? 20 : 13) + Math.min(12, Math.log2(1 + value) * 1.4)) + 'px';
  d.el.style.display = 'block';
  d.el.style.animation = 'none';
  void d.el.offsetWidth;
  d.el.style.animation = '';
}

const tmp = new THREE.Vector3();
export function updateDmgNums(dt, camera) {
  for (const d of pool) {
    if (d.t <= 0) continue;
    d.t -= dt; d.y += dt * 2.4; d.x += d.vx * dt;
    tmp.set(d.x, d.y, d.z).project(camera);
    if (d.t <= 0 || tmp.z > 1) { d.el.style.display = 'none'; d.t = 0; continue; }
    d.el.style.left = ((tmp.x + 1) / 2 * innerWidth) + 'px';
    d.el.style.top = ((1 - tmp.y) / 2 * innerHeight) + 'px';
    d.el.style.opacity = Math.min(1, d.t * 4);
  }
}

export function clearDmgNums() {
  for (const d of pool) { d.t = 0; d.el.style.display = 'none'; }
}
