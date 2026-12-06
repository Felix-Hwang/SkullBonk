import * as THREE from 'three';

export const OUTLINE_COLOR = 0x3d2638;
const BANDS = [118, 196, 255];

let ramp = null;

export function toonRamp() {
  if (ramp) return ramp;
  ramp = new THREE.DataTexture(new Uint8Array(BANDS), BANDS.length, 1, THREE.RedFormat);
  ramp.minFilter = ramp.magFilter = THREE.NearestFilter;
  ramp.generateMipmaps = false;
  ramp.needsUpdate = true;
  return ramp;
}

export function toonMaterial(params = {}, flat = false) {
  const m = new THREE.MeshToonMaterial({ gradientMap: toonRamp(), ...params });
  if (flat) m.flatShading = true;
  return m;
}

export function toonFrom(src) {
  const m = toonMaterial({
    color: src.color, map: src.map, vertexColors: src.vertexColors,
    emissive: src.emissive, emissiveIntensity: src.emissiveIntensity,
  }, src.flatShading);
  m.name = src.name;
  return m;
}

const vec3 = ([r, g, b]) => `vec3(${r.toFixed(3)}, ${g.toFixed(3)}, ${b.toFixed(3)})`;

// Fresnel edge light. Multiplied by the instance color, so tinted instances glow in their tint.
export function addRim(shader, rgb, strength = 0.55) {
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vRimTint;')
    .replace('#include <color_vertex>', `#include <color_vertex>
vRimTint = vec3(1.0);
#ifdef USE_INSTANCING_COLOR
vRimTint = instanceColor;
#endif`);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vRimTint;')
    .replace('#include <opaque_fragment>', `float rimF = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 2.5);
outgoingLight += ${vec3(rgb)} * vRimTint * rimF * ${strength.toFixed(3)};
#include <opaque_fragment>`);
}

export function withRim(material, rgb, strength) {
  const prev = material.onBeforeCompile;
  material.onBeforeCompile = (shader, renderer) => {
    prev?.call(material, shader, renderer);
    addRim(shader, rgb, strength);
  };
  const key = material.customProgramCacheKey.bind(material);
  material.customProgramCacheKey = () => `${key()}|rim:${rgb}`;
  return material;
}

// Inverted hull: back faces pushed out along `dir` (a GLSL expression for the push direction).
export function outlineMaterial(width, { dir = 'normal', patch = null, key = '' } = {}) {
  const m = new THREE.MeshBasicMaterial({ color: OUTLINE_COLOR, side: THREE.BackSide });
  m.customProgramCacheKey = () => `outline:${dir}:${key}`;
  m.onBeforeCompile = shader => {
    patch?.(shader);
    shader.uniforms.outlineWidth = { value: width };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float outlineWidth;')
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
transformed += normalize(${dir}) * outlineWidth;`);
  };
  return m;
}

// Normals averaged across vertices that share a position, so split (flat) edges do not crack the hull.
function smoothNormals(geometry) {
  const pos = geometry.attributes.position, n = geometry.attributes.normal;
  const sums = new Map(), keys = [];
  for (let i = 0; i < pos.count; i++) {
    const k = `${pos.getX(i).toFixed(4)},${pos.getY(i).toFixed(4)},${pos.getZ(i).toFixed(4)}`;
    keys.push(k);
    const s = sums.get(k) ?? sums.set(k, new THREE.Vector3()).get(k);
    s.x += n.getX(i); s.y += n.getY(i); s.z += n.getZ(i);
  }
  const out = new Float32Array(pos.count * 3);
  keys.forEach((k, i) => { const s = sums.get(k).normalize(); out.set([s.x, s.y, s.z], i * 3); });
  const g = geometry.clone();
  g.setAttribute('normal', new THREE.BufferAttribute(out, 3));
  return g;
}

// Adds a skinned outline hull next to every skinned mesh under root.
export function addHulls(root, width) {
  const material = outlineMaterial(width, { dir: 'objectNormal', key: 'skin' });
  const sources = [];
  root.traverse(o => { if (o.isSkinnedMesh) sources.push(o); });
  for (const src of sources) {
    const hull = new THREE.SkinnedMesh(smoothNormals(src.geometry), material);
    hull.bind(src.skeleton, src.bindMatrix);
    hull.position.copy(src.position);
    hull.quaternion.copy(src.quaternion);
    hull.scale.copy(src.scale);
    hull.frustumCulled = false;
    src.parent.add(hull);
  }
  return material;
}
