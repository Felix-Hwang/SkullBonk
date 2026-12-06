import * as THREE from 'three';

// Vertex animation texture (VAT) playback for InstancedMesh.
// Texture layout: one row per baked frame, one texel per source vertex (looked up by the
// `_vatindex` attribute baked into the GLB), RGBA float32 = glTF-space position.

export async function loadVat(loader, glbUrl, metaUrl) {
  const [gltf, meta] = await Promise.all([
    loader.loadAsync(glbUrl),
    fetch(metaUrl).then(r => r.json()),
  ]);
  const texUrl = new URL(meta.texture, new URL(metaUrl, location.href));
  const buf = await fetch(texUrl).then(r => r.arrayBuffer());
  const texture = new THREE.DataTexture(new Float32Array(buf), meta.vertexCount, meta.frameCount, THREE.RGBAFormat, THREE.FloatType);
  texture.minFilter = texture.magFilter = THREE.NearestFilter;
  texture.needsUpdate = true;

  let source = null;
  gltf.scene.traverse(o => { if (o.isMesh && !source) source = o; });
  return { geometry: source.geometry, texture, meta };
}

// rim: optional fresnel edge color, multiplied by the instance color so tinted instances glow in their tint.
export function createVatMaterial(texture, fps = 24, { rim = null } = {}) {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const uniforms = { vatTex: { value: texture }, vatTime: { value: 0 }, vatFps: { value: fps } };
  material.userData.vat = uniforms;
  material.customProgramCacheKey = () => `vat:${rim ?? ''}`;
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    if (rim) addRim(shader, rim);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
uniform sampler2D vatTex;
uniform float vatTime;
uniform float vatFps;
attribute float _vatindex;
attribute vec3 vatAnim; // x: first frame row, y: frame count, z: time offset (s)
vec3 vatPosition() {
  float f = mod((vatTime + vatAnim.z) * vatFps, vatAnim.y);
  float f0 = floor(f);
  float f1 = mod(f0 + 1.0, vatAnim.y);
  int col = int(_vatindex + 0.5);
  vec3 a = texelFetch(vatTex, ivec2(col, int(vatAnim.x + f0)), 0).xyz;
  vec3 b = texelFetch(vatTex, ivec2(col, int(vatAnim.x + f1)), 0).xyz;
  return mix(a, b, f - f0);
}`)
      .replace('#include <begin_vertex>', 'vec3 transformed = vatPosition();');
  };
  return material;
}

function addRim(shader, [r, g, b]) {
  const rgb = `vec3(${r.toFixed(3)}, ${g.toFixed(3)}, ${b.toFixed(3)})`;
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
outgoingLight += ${rgb} * vRimTint * rimF * 0.55;
#include <opaque_fragment>`);
}

// Per-instance clip control: setClip(i, 'Run', timeOffset)
export function createVatInstances(vat, material, count) {
  const geometry = vat.geometry.clone();
  const anim = new THREE.InstancedBufferAttribute(new Float32Array(count * 3), 3);
  anim.setUsage(THREE.DynamicDrawUsage);
  geometry.setAttribute('vatAnim', anim);
  const mesh = new THREE.InstancedMesh(geometry, material, count);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.frustumCulled = false;
  mesh.setClip = (i, name, offset = 0) => {
    const c = vat.meta.clips[name];
    anim.setXYZ(i, c.start, c.frames, offset);
    anim.needsUpdate = true;
  };
  return mesh;
}
