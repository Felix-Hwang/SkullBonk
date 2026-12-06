import * as THREE from 'three';

const VERT = `
#include <fog_pars_vertex>
attribute vec3 color;
varying vec3 vColor;
varying vec2 vWorld;
void main() {
  vColor = color;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}`;

const FRAG = `
#include <fog_pars_fragment>
uniform float uTime;
varying vec3 vColor;
varying vec2 vWorld;
float wave(vec2 p, vec2 dir, float freq, float speed) { return sin(dot(p, dir) * freq + uTime * speed); }
void main() {
  vec2 p = vWorld;
  float w = wave(p, vec2(0.8, 0.6), 0.9, 1.3) + wave(p, vec2(-0.5, 0.9), 1.4, 1.7) + wave(p, vec2(0.2, -1.0), 2.3, 2.1);
  float crest = smoothstep(2.1, 2.7, w);
  float glint = step(0.985, fract(sin(dot(floor(p * 2.0), vec2(12.9898, 78.233))) * 43758.5453 + uTime * 0.35));
  vec3 col = vColor * (0.9 + 0.08 * w) + vec3(0.55, 0.75, 0.85) * crest * 0.35 + vec3(1.2) * glint * 0.5;
  gl_FragColor = vec4(col, 0.82);
  #include <fog_fragment>
}`;

// Replaces the map's 'Water' material with a translucent rippling surface. Returns a per-frame tick.
export function applyWater(root) {
  const mat = new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uTime: { value: 0 } }]),
  });
  root.traverse(o => {
    if (o.isMesh && o.material.name === 'Water') { o.material = mat; o.renderOrder = 1; }
  });
  return time => { mat.uniforms.uTime.value = time; };
}
