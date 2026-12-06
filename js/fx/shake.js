import { settings } from '../settings.js';

// Trauma-based camera shake: offset grows with trauma², trauma decays linearly.
const MAX_OFFSET = 0.6, MAX_ROLL = 0.04, DECAY = 1.6;
let trauma = 0, clock = 0, frameBudget = 0;

const wobble = (t, seed) => Math.sin(t * 37.1 + seed * 11.3) * 0.6 + Math.sin(t * 71.7 + seed * 5.1) * 0.4;

export function addShake(amount) {
  trauma = Math.min(1, trauma + amount);
}

// Small repeated shakes (kills) share a per-frame budget so a mass kill doesn't max out trauma.
export function addShakeSmall(amount) {
  const a = Math.min(amount, frameBudget);
  frameBudget -= a;
  addShake(a);
}

export function resetShake() { trauma = 0; }

export function shakeOffset(dt, out) {
  clock += dt;
  frameBudget = 0.08;
  trauma = Math.max(0, trauma - DECAY * dt);
  const s = trauma * trauma * settings.shake;
  out.x = s * MAX_OFFSET * wobble(clock, 1);
  out.y = s * MAX_OFFSET * wobble(clock, 2);
  out.z = s * MAX_OFFSET * wobble(clock, 3);
  out.roll = s * MAX_ROLL * wobble(clock, 4);
  return out;
}
