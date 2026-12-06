// Nearest living enemy index within r of (x, z), or -1. `skip` excludes indices (a Set).
export function nearestEnemy(enemies, x, z, r, skip) {
  let best = -1, bd = r * r;
  enemies.forNear(x, z, r, k => {
    if (enemies.hp[k] <= 0 || skip?.has(k)) return;
    const dx = enemies.x[k] - x, dz = enemies.z[k] - z, dd = dx * dx + dz * dz;
    if (dd < bd) { bd = dd; best = k; }
  });
  return best;
}

// Nearest enemy or (half the time, when close) the boss, as [x, z]; null when nothing is in range.
export function nearestTarget(enemies, boss, S, r) {
  const k = nearestEnemy(enemies, S.x, S.z, r);
  if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < r * 0.9 && (k === -1 || Math.random() < 0.5)) return [boss.x, boss.z];
  return k === -1 ? null : [enemies.x[k], enemies.z[k]];
}

// A crowded spot: tries a few random nearby enemies and keeps the one with the most neighbours.
export function crowdedPoint(enemies, S, r) {
  const candidates = [];
  enemies.forNear(S.x, S.z, r, k => {
    if (enemies.hp[k] > 0 && Math.hypot(enemies.x[k] - S.x, enemies.z[k] - S.z) < r) candidates.push(k);
  });
  if (!candidates.length) return null;
  let best = candidates[0], bestN = -1;
  for (let i = 0; i < 6; i++) {
    const k = candidates[Math.floor(Math.random() * candidates.length)];
    let count = 0;
    enemies.forNear(enemies.x[k], enemies.z[k], 3, () => { count++; });
    if (count > bestN) { bestN = count; best = k; }
  }
  return [enemies.x[best], enemies.z[best]];
}

// Calls fn(k) for living enemies within radius r of (x, z).
export function eachInRadius(enemies, x, z, r, fn) {
  enemies.forNear(x, z, r, k => {
    if (enemies.hp[k] <= 0) return;
    const dx = enemies.x[k] - x, dz = enemies.z[k] - z;
    if (dx * dx + dz * dz < r * r) fn(k);
  });
}

export const lv = (table, level) => table[Math.min(table.length, level) - 1];
