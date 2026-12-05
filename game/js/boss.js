import * as THREE from 'three';
import { findClip } from './anim.js';

const SCALE = 0.8;
const ROAR_TIME = 1.6, ATTACK_TIME = 1.15, SLAM_AT = 0.58, DEATH_LINGER = 2.6;
const FLASH = new THREE.Color(0xffffff);

function bossMaterials(root) {
  const mats = new Set();
  root.traverse(o => { if (o.isMesh) mats.add(o.material); });
  return [...mats].map(m => ({ m, emissive: m.emissive.clone(), intensity: m.emissiveIntensity }));
}

export function createBoss(gltf, scene) {
  const root = gltf.scene;
  root.scale.setScalar(SCALE);
  root.visible = false;
  scene.add(root);
  const mixer = new THREE.AnimationMixer(root);
  const actions = {};
  for (const name of ['Walk', 'Attack', 'Roar', 'Death']) {
    const a = mixer.clipAction(findClip(gltf, name));
    if (name !== 'Walk') { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; }
    actions[name] = a;
  }
  const mats = bossMaterials(root);
  let current = null;

  const B = { on: false, x: 0, z: 0, y: 0, hp: 0, max: 0, n: 0, flash: 0, state: 'gone', t: 0, slammed: false };

  const play = name => {
    const a = actions[name];
    a.reset().play();
    if (current && current !== a) current.crossFadeTo(a, 0.15, false);
    current = a;
  };
  const enter = state => { B.state = state; B.t = 0; };

  B.clear = () => { B.on = false; B.n = 0; enter('gone'); root.visible = false; };

  B.spawn = (S, lim) => {
    B.n++;
    B.on = true;
    B.max = B.hp = 900 * B.n * (1 + S.t / 240);
    const a = Math.random() * 6.283;
    B.x = Math.max(-lim, Math.min(lim, S.x + Math.cos(a) * 26));
    B.z = Math.max(-lim, Math.min(lim, S.z + Math.sin(a) * 26));
    root.visible = true;
    enter('roar');
    play('Roar');
  };

  B.damage = dmg => {
    if (!B.on) return;
    B.hp -= dmg;
    B.flash = 0.08;
  };

  B.kill = () => { B.on = false; enter('dying'); play('Death'); };

  B.update = (dt, S, groundAt, hurtPlayer) => {
    if (B.state === 'gone') return;
    B.t += dt;
    const dx = S.x - B.x, dz = S.z - B.z, d = Math.hypot(dx, dz) || 1;
    if (B.state === 'dying') {
      if (B.t > DEATH_LINGER) { enter('gone'); root.visible = false; }
      return;
    }
    if (B.state === 'roar' && B.t > ROAR_TIME) { enter('walk'); play('Walk'); }
    if (B.state === 'walk') {
      if (d > 2.4) { B.x += dx / d * 2.6 * dt; B.z += dz / d * 2.6 * dt; }
      if (d < 3.4) { enter('attack'); B.slammed = false; play('Attack'); }
    }
    if (B.state === 'attack') {
      if (!B.slammed && B.t > SLAM_AT) {
        B.slammed = true;
        if (d < 3.8 && Math.abs(B.y - S.y) < 3) hurtPlayer(22);
      }
      if (B.t > ATTACK_TIME) { enter('walk'); play('Walk'); }
    }
    if (d < 1.8 && Math.abs(B.y - S.y) < 3) hurtPlayer(10);
    B.y = groundAt(B.x, B.z);
    B.flash = Math.max(0, B.flash - dt);
  };

  B.sync = (dt, S) => {
    if (!root.visible) return;
    root.position.set(B.x, B.y, B.z);
    if (B.state !== 'dying') root.rotation.y = Math.atan2(S.x - B.x, S.z - B.z);
    for (const { m, emissive, intensity } of mats) {
      if (B.flash > 0) { m.emissive.copy(FLASH); m.emissiveIntensity = 0.6; }
      else { m.emissive.copy(emissive); m.emissiveIntensity = intensity; }
    }
    mixer.update(dt);
  };

  return B;
}
