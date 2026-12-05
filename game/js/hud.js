import * as THREE from 'three';

export const $ = id => document.getElementById(id);

export function fmt(t) {
  t = Math.floor(t);
  return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
}

export function updateHud(S) {
  $('xpfill').style.width = Math.min(100, S.xp / S.next * 100) + '%';
  $('lvl').textContent = 'LV ' + S.lvl;
  $('hpfill').style.width = Math.max(0, S.hp / S.maxHp * 100) + '%';
  $('hptext').textContent = Math.max(0, Math.ceil(S.hp)) + '/' + S.maxHp;
  $('timer').textContent = fmt(S.t);
}

let bannerT = 0;
export function showBanner(text) {
  $('banner').textContent = text;
  $('banner').style.display = 'block';
  bannerT = 2;
}
export function tickBanner(dt) {
  if (bannerT > 0 && (bannerT -= dt) <= 0) $('banner').style.display = 'none';
}

export function showBossBar(name) { $('bossname').textContent = name; $('boss').style.display = 'block'; }
export function hideBossBar() { $('boss').style.display = 'none'; }
export function setBossHp(frac) { $('bossfill').style.width = Math.max(0, frac * 100) + '%'; }

// Floating damage numbers: a small DOM pool, capped per frame by `budget`.
const pool = [];
for (let i = 0; i < 40; i++) {
  const el = document.createElement('div');
  el.className = 'dmg px o';
  el.style.display = 'none';
  $('dmgs').appendChild(el);
  pool.push({ el, t: 0, x: 0, y: 0, z: 0 });
}
let next = 0;
export const dmgBudget = { n: 0 };

export function dmgNum(x, y, z, value, color = '#fff', force = false) {
  if (!force) { if (dmgBudget.n <= 0) return; dmgBudget.n--; }
  const d = pool[next++ % pool.length];
  Object.assign(d, { t: 0.6, x, y, z });
  d.el.textContent = Math.round(value);
  d.el.style.color = color;
  d.el.style.display = 'block';
}

const tmp = new THREE.Vector3();
export function updateDmg(dt, camera) {
  for (const d of pool) {
    if (d.t <= 0) continue;
    d.t -= dt; d.y += dt * 2.2;
    tmp.set(d.x, d.y, d.z).project(camera);
    if (d.t <= 0 || tmp.z > 1) { d.el.style.display = 'none'; d.t = 0; continue; }
    d.el.style.left = ((tmp.x + 1) / 2 * innerWidth) + 'px';
    d.el.style.top = ((1 - tmp.y) / 2 * innerHeight) + 'px';
    d.el.style.opacity = Math.min(1, d.t * 3);
  }
}
