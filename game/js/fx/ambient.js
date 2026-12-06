import * as THREE from 'three';
import { fx } from './index.js';
import { F_TWINKLE } from './sprites.js';

// Per-region sky, fog and light tone, plus drifting particles around the player.
const MOODS = {
  plaza: { sky: 0x9ad8ff, sun: 0xfff0d2, hemi: 0xfff3e4, near: 38, far: 90 },
  castle: { sky: 0xa8dcff, sun: 0xfff3dc, hemi: 0xfff1e8, near: 40, far: 92 },
  forest: { sky: 0x9edcb4, sun: 0xf8ffd2, hemi: 0xeaffe2, near: 32, far: 82 },
  swamp: { sky: 0xa092c0, sun: 0xecdcff, hemi: 0xdccaf4, near: 26, far: 74 },
  highlands: { sky: 0xffd2ac, sun: 0xffe8c8, hemi: 0xfff4e4, near: 36, far: 88 },
};
const GROUND_BOUNCE = 0x8a6a58;

const rnd = s => (Math.random() - 0.5) * s;

const EMITTERS = {
  plaza: { rate: 3, emit: (x, g, z) => mote(x, g, z, [1.2, 1.15, 0.9]) },
  castle: { rate: 6, emit: (x, g, z) => mote(x, g, z, [1.5, 1.3, 0.8]) },
  forest: { rate: 14, emit: firefly },
  swamp: { rate: 7, emit: mist },
  highlands: { rate: 16, emit: ember },
};

function mote(x, g, z, color) {
  fx.glow.emit(x, g + 1 + Math.random() * 4, z, rnd(0.4), -0.15, rnd(0.4), 4, 0.12, 0.12, color, { alpha: 0.6, flags: F_TWINKLE });
}

function firefly(x, g, z) {
  fx.glow.emit(x, g + 0.4 + Math.random() * 2.2, z, rnd(1.2), rnd(0.6), rnd(1.2), 3 + Math.random() * 2, 0.38, 0.08,
    [1.3, 2.0, 0.4], { flags: F_TWINKLE, drag: 0.3 });
}

function mist(x, g, z) {
  fx.smoke.emit(x, g + 0.3 + Math.random() * 0.6, z, rnd(0.6), 0.05, rnd(0.6), 5, 3 + Math.random() * 2, 6,
    [0.62, 0.58, 0.78], { alpha: 0.15 });
  if (Math.random() < 0.25) {
    fx.glow.emit(x, g + 0.5 + Math.random(), z, 0, 0.4, 0, 2.5, 0.25, 0, [0.5, 1.6, 0.8], { flags: F_TWINKLE });
  }
}

function ember(x, g, z) {
  fx.glow.emit(x, g + Math.random() * 1.5, z, rnd(1.5), 1 + Math.random() * 1.5, rnd(1.5), 2.5, 0.26, 0.04,
    [2.2, 0.9, 0.25], { flags: F_TWINKLE, drag: 0.4 });
}

export function createAmbient(view, enabled) {
  const { scene } = view, fog = scene.fog;
  const cur = { sky: new THREE.Color(MOODS.plaza.sky), sun: new THREE.Color(), hemi: new THREE.Color(), near: fog.near, far: fog.far };
  const goal = new THREE.Color();
  cur.sun.copy(view.sun.color);
  cur.hemi.copy(view.hemi.color);
  view.hemi.groundColor.setHex(GROUND_BOUNCE);
  let carry = 0;

  function blend(mood, k) {
    cur.sky.lerp(goal.setHex(mood.sky), k);
    cur.sun.lerp(goal.setHex(mood.sun), k);
    cur.hemi.lerp(goal.setHex(mood.hemi), k);
    cur.near += (mood.near - cur.near) * k;
    cur.far += (mood.far - cur.far) * k;
    scene.background.copy(cur.sky);
    fog.color.copy(cur.sky);
    fog.near = cur.near;
    fog.far = cur.far;
    view.sun.color.copy(cur.sun);
    view.hemi.color.copy(cur.hemi);
  }

  function spawn(region, dt, S) {
    const em = EMITTERS[region];
    carry += em.rate * fx.q * dt;
    for (; carry >= 1; carry--) {
      const a = Math.random() * Math.PI * 2, d = 3 + Math.random() * 20;
      const x = S.x + Math.cos(a) * d, z = S.z + Math.sin(a) * d;
      em.emit(x, fx.groundAt(x, z), z);
    }
  }

  return {
    update(dt, S) {
      const region = S.region ?? 'plaza';
      blend(MOODS[region] ?? MOODS.plaza, Math.min(1, dt * 0.8));
      if (enabled && !S.paused) spawn(region, dt, S);
    },
  };
}
