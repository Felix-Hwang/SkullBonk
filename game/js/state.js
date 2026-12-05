// Run state (S) and weapon upgrades (U), shared by every system.
export const S = { god: false };
export const U = {};

export function resetState() {
  Object.assign(S, {
    t: 0, x: 0, z: 0, y: 0, vy: 0, grounded: true, jumps: 0, face: 0,
    hp: 100, maxHp: 100, lvl: 1, xp: 0, next: 6, kills: 0, inv: 0,
    dead: false, paused: true, spawnAcc: 0, nextBoss: 120,
  });
  Object.assign(U, { dmg: 10, rate: 1.0, count: 1, pierce: 0, speed: 7, magnet: 3.2, wave: 0, orbs: 0 });
}
