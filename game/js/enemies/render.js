import * as THREE from 'three';
import { createVatInstances, createVatMaterial, patchVat } from '../../../assets/js/vat.js';
import { elasticOut } from '../fx/ease.js';
import { addRim, outlineMaterial, toonMaterial } from '../fx/toon.js';
import { writeTRS } from '../instancing.js';
import { isTouch } from '../input.js';
import { qualityPreset } from '../settings.js';
import { createShadows } from './shadows.js';
import { ELITE, TYPES } from './types.js';

const WHITE = [1, 1, 1], ICE = [0.55, 0.9, 1.7], DEATH = [4, 4, 4], RIM = [0.75, 0.85, 1.0];
const OUTLINE_WIDTH = 0.035;
const BREATHE = `vec3 transformed = vatPosition();
float vatBreath = sin((vatTime + vatAnim.z) * 4.2);
transformed.y *= 1.0 + 0.045 * vatBreath;
transformed.xz *= 1.0 - 0.025 * vatBreath;
transformed.y += 0.025 * (vatBreath + 1.0);`;

// Idle breathing and a slight bob, phased per instance by its clip time offset.
const breathe = shader => {
  shader.vertexShader = shader.vertexShader.replace('vec3 transformed = vatPosition();', BREATHE);
};

// One VAT InstancedMesh per model. Monsters without a baked model fall back to the goblin, tinted.
export function createEnemyRender(vats, scene, max) {
  const groups = {}, outlined = qualityPreset(isTouch).fx >= 0.6;
  const groupOf = TYPES.map(T => {
    const key = vats[T.id] ? T.id : 'goblin';
    if (!groups[key]) groups[key] = makeGroup(vats[key], scene, max, outlined);
    return { g: groups[key], placeholder: key !== T.id };
  });
  const shadows = createShadows(scene, max);
  const attackTime = groupOf.map(({ g }) => g.ATTACK.frames / g.ATTACK.fps);

  function sync(E, time, S) {
    for (const g of Object.values(groups)) g.n = 0;
    for (let k = 0; k < E.count; k++) {
      const T = TYPES[E.type[k]], { g, placeholder } = groupOf[E.type[k]], i = g.n++;
      let s = E.scale[k], sy = s;
      if (E.dying[k]) { const p = 1 - E.dieT[k] / 0.12; s *= 1 + p * 0.5; sy *= 1 + p * 0.3; }
      else if (E.flash[k] > 0) { s *= 1.14; sy *= 0.82; }
      if (E.rise[k] > 0) { const e = elasticOut(1 - E.rise[k]); sy *= e; s *= 0.55 + 0.45 * e; }
      writeTRS(g.im, i, E.x[k], E.y[k], E.z[k], Math.atan2(S.x - E.x[k], S.z - E.z[k]), s, sy);
      let c = placeholder ? T.tint : WHITE, f = 1;
      if (E.elite[k]) c = ELITE.tint;
      if (E.freeze[k] > 0) c = ICE;
      if (E.dying[k]) c = DEATH;
      else if (E.flash[k] > 0) f = 3;
      else if (T.behavior === 'phase') f = 0.75 + 0.35 * Math.sin(time * 9 + E.phase[k] * 5);
      const o = i * 3;
      g.ic[o] = c[0] * f; g.ic[o + 1] = c[1] * f; g.ic[o + 2] = c[2] * f;
      const attacking = E.atk[k] >= 0 && E.freeze[k] <= 0;
      const clip = attacking ? g.ATTACK : g.RUN;
      g.an[o] = clip.start; g.an[o + 1] = clip.frames;
      g.an[o + 2] = E.freeze[k] > 0 ? -time + E.phase[k] : attacking ? -E.atk[k] : E.phase[k];
    }
    for (const g of Object.values(groups)) {
      g.mesh.count = g.n;
      if (g.outline) g.outline.count = g.n;
      g.mesh.instanceMatrix.needsUpdate = true;
      g.mesh.instanceColor.needsUpdate = true;
      g.mesh.geometry.attributes.vatAnim.needsUpdate = true;
      g.material.userData.vat.vatTime.value = time;
    }
    shadows.sync(E);
  }

  return { sync, attackTime };
}

function makeGroup(vat, scene, max, outlined) {
  const material = createVatMaterial(vat.texture, 24, {
    normals: vat.normals, emit: !!vat.geometry.attributes._emit, material: toonMaterial({ vertexColors: true }), extend: s => { breathe(s); addRim(s, RIM); }, key: 'enemy',
  });
  const mesh = createVatInstances(vat, material, max);
  mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3);
  mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
  mesh.count = 0;
  scene.add(mesh);
  const outline = outlined ? makeOutline(vat, mesh, scene, max) : null;
  return {
    mesh, material, outline, n: 0,
    im: mesh.instanceMatrix.array, ic: mesh.instanceColor.array, an: mesh.geometry.attributes.vatAnim.array,
    RUN: vat.meta.clips.Run, ATTACK: vat.meta.clips.Attack,
  };
}

// Back-face hull sharing the body's geometry, clip attribute and instance matrices.
function makeOutline(vat, body, scene, max) {
  const uniforms = body.material.userData.vat;
  const material = outlineMaterial(OUTLINE_WIDTH, {
    dir: vat.normals ? 'vatNormal()' : 'normal', key: 'vat', patch: s => { patchVat(s, uniforms, !!vat.normals); breathe(s); },
  });
  const mesh = new THREE.InstancedMesh(body.geometry, material, max);
  mesh.instanceMatrix = body.instanceMatrix;
  mesh.frustumCulled = false;
  mesh.count = 0;
  scene.add(mesh);
  return mesh;
}
