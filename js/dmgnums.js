import * as THREE from 'three';

// Floating damage numbers: a DOM pool, capped per frame by the budget except for forced ones.
const POOL = 60, LIFE = 0.75, MERGE_GAP = 0.25, MERGE_SPAN = 0.6, MERGE_R2 = 0.8;
const pool = [];
let next = 0, budget = 0;

export function initDmgNums(container) {
  for (let i = 0; i < POOL; i++) {
    const el = document.createElement('div');
    el.className = 'dmg';
    el.style.display = 'none';
    container.appendChild(el);
    pool.push({ el, t: 0, x: 0, y: 0, z: 0, vx: 0, v: 0, kind: 'n', ox: 0, oz: 0, age: 0, shownOpacity: 1 });
  }
}

export function resetDmgBudget() { budget = 10; }

// Recent plain hits on the same spot add into one growing number instead of stacking.
function findMergeable(x, z, kind) {
  if (kind !== 'n') return null;
  for (const d of pool) {
    if (d.t > LIFE - MERGE_GAP && d.age < MERGE_SPAN && d.kind === 'n' && (d.ox - x) ** 2 + (d.oz - z) ** 2 < MERGE_R2) return d;
  }
  return null;
}

const POP = [{ scale: 1.8 }, { scale: 1 }];
const CRIT_POP = [{ scale: 3.2, rotate: '-16deg' }, { scale: 1.25, rotate: '-4deg' }, { scale: 1, rotate: '-6deg' }];

function sizeClass(kind, v) {
  if (kind === 'crit') return v >= 100 ? 's24' : 's16';
  return kind === 'hurt' || kind === 'boss' || v >= 60 ? 's16' : '';
}

function show(d, kind) {
  const v = Math.round(d.v);
  const text = kind === 'crit' ? v + '!' : kind === 'heal' ? '+' + v : String(v);
  if (d.el.textContent !== text) d.el.textContent = text;
  d.el.className = `dmg k-${kind} ${sizeClass(kind, v)}`;
  d.el.style.display = 'block';
  d.el.style.opacity = 1;
  d.shownOpacity = 1;
  d.el.getAnimations().forEach(a => a.cancel());
  d.el.animate(kind === 'crit' ? CRIT_POP : POP, { duration: 240, easing: 'steps(3, end)', fill: 'forwards' });
}

// kind: 'n' normal, 'crit', 'boss', 'heal', 'hurt'
export function dmgNum(x, y, z, value, kind = 'n', force = false) {
  if (!pool.length) return;
  const merged = findMergeable(x, z, kind);
  if (merged) { merged.v += value; merged.t = LIFE; show(merged, kind); return; }
  if (!force && kind !== 'crit') { if (budget <= 0) return; budget--; }
  const d = pool[next++ % POOL];
  Object.assign(d, { t: LIFE, age: 0, x, y, z, ox: x, oz: z, vx: (Math.random() - 0.5) * (kind === 'crit' ? 3 : 1.2), v: value, kind });
  show(d, kind);
}

const tmp = new THREE.Vector3();
export function updateDmgNums(dt, camera, w, h) {
  for (const d of pool) {
    if (d.t <= 0) continue;
    d.t -= dt; d.age += dt; d.y += dt * 2.4; d.x += d.vx * dt;
    tmp.set(d.x, d.y, d.z).project(camera);
    if (d.t <= 0 || tmp.z > 1) { d.el.style.display = 'none'; d.t = 0; continue; }
    d.el.style.translate = `${Math.round((tmp.x + 1) / 2 * w)}px ${Math.round((1 - tmp.y) / 2 * h)}px`;
    const opacity = Math.round(Math.min(1, d.t * 4) * 10) / 10;
    if (opacity !== d.shownOpacity) { d.shownOpacity = opacity; d.el.style.opacity = opacity; }
  }
}

export function clearDmgNums() {
  for (const d of pool) { d.t = 0; d.el.style.display = 'none'; }
}
