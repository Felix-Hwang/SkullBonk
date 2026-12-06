import * as THREE from 'three';
import { shakeOffset } from './fx/shake.js';

const SKY = 0x8fd0ff;
const BASE_FOV = 60, PITCH = 0.78;

// Renders at `scale` × the viewport's CSS size (never above the device pixel ratio); resH caps the height for benchmarks.
export function createView(canvas, container, antialias) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(SKY);
  scene.fog = new THREE.Fog(SKY, 36, 88);
  // fog hides everything past 88 m, so the far plane can cull map chunks
  const camera = new THREE.PerspectiveCamera(BASE_FOV, 16 / 9, 0.1, 95);
  const hemi = new THREE.HemisphereLight(0xdff3ff, 0x5a4a3a, 1.15);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 1.6);
  sun.position.set(30, 50, 20);
  scene.add(sun);

  const view = {
    renderer, scene, camera, hemi, sun, antialias, post: null,
    resH: 9999, scale: 1, cssW: 1, cssH: 1, height: 1,
    resize() {
      view.cssW = Math.max(1, container.clientWidth);
      view.cssH = Math.max(1, container.clientHeight);
      const k = Math.min(view.scale, devicePixelRatio || 1);
      const h = Math.max(1, Math.min(view.resH, Math.round(view.cssH * k)));
      const w = Math.max(1, Math.round(h * view.cssW / view.cssH));
      renderer.setSize(w, h, false);
      view.post?.setSize(w, h);
      view.height = h;
      camera.aspect = view.cssW / view.cssH;
      camera.updateProjectionMatrix();
    },
  };
  new ResizeObserver(() => view.resize()).observe(container);
  view.resize();
  return view;
}

const base = new THREE.Vector3(), target = new THREE.Vector3(), shake = { x: 0, y: 0, z: 0, roll: 0 };
let fovKick = 0;

export function kickFov(amount) { fovKick = Math.max(fovKick, amount); }

// Third-person follow: smoothed base position, then unsmoothed shake on top.
export function followCamera(camera, S, yaw, zoom, dt, groundAt) {
  const cx = S.x + Math.sin(yaw) * Math.cos(PITCH) * zoom;
  const cz = S.z + Math.cos(yaw) * Math.cos(PITCH) * zoom;
  const cy = Math.max(S.y + 1.6 + Math.sin(PITCH) * zoom, groundAt(cx, cz) + 1.2);
  base.lerp(target.set(cx, cy, cz), Math.min(1, dt * 10));
  shakeOffset(dt, shake);
  camera.position.set(base.x + shake.x, base.y + shake.y, base.z + shake.z);
  camera.lookAt(S.x + shake.x * 0.5, S.y + 1.6 + shake.y * 0.5, S.z + shake.z * 0.5);
  camera.rotateZ(shake.roll);
  fovKick = Math.max(0, fovKick - dt * 20);
  const fov = BASE_FOV + fovKick;
  if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
}

export function snapCamera(S) { base.set(S.x, S.y + 12, S.z + 12); }
