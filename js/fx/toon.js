import * as THREE from 'three';

// Low-poly look: flat-shaded Lambert, no outlines or rim lights.
export function toonMaterial(params = {}) {
  return new THREE.MeshLambertMaterial({ flatShading: true, ...params });
}

export function toonFrom(src) {
  const m = toonMaterial({
    color: src.color, map: src.map, vertexColors: src.vertexColors,
    emissive: src.emissive, emissiveIntensity: src.emissiveIntensity,
  });
  m.name = src.name;
  return m;
}
