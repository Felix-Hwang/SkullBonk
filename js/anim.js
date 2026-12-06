import * as THREE from 'three';

export function approach(v, target, step) {
  return v < target ? Math.min(target, v + step) : Math.max(target, v - step);
}

// Splits a clip by bone so an upper-body action (throw, flinch) can replace only the upper half.
export function splitClip(clip, upperBones) {
  const upper = [], lower = [];
  for (const t of clip.tracks) (upperBones.has(t.name.split('.')[0]) ? upper : lower).push(t);
  return {
    upper: new THREE.AnimationClip(clip.name + '_upper', clip.duration, upper),
    lower: new THREE.AnimationClip(clip.name + '_lower', clip.duration, lower),
  };
}

export function findClip(gltf, name) {
  const c = gltf.animations.find(a => a.name === name);
  if (!c) throw new Error(`missing animation ${name}`);
  return c;
}
