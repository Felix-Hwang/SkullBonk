import * as THREE from 'three';

const SKY = 0x8fd0ff;

const nativeHeight = () => Math.round(innerHeight * Math.min(devicePixelRatio, 2));

export function createView(canvas, resH, antialias) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(SKY);
  scene.fog = new THREE.Fog(SKY, 26, 62);
  // fog hides everything past 62 m, so the far plane can cull map chunks
  const camera = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 70);
  scene.add(new THREE.HemisphereLight(0xdff3ff, 0x5a4a3a, 1.15));
  const sun = new THREE.DirectionalLight(0xfff1d6, 1.6);
  sun.position.set(30, 50, 20);
  scene.add(sun);

  const view = {
    renderer, scene, camera, resH,
    resize() {
      const h = Math.min(view.resH, nativeHeight());
      const w = Math.max(1, Math.round(h * innerWidth / innerHeight));
      renderer.setSize(w, h, false);
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
    },
  };
  addEventListener('resize', view.resize);
  view.resize();
  return view;
}

const camTarget = new THREE.Vector3();

export function followCamera(camera, S, yaw, dt, groundAt) {
  const pitch = 0.66, dist = 12;
  const cx = S.x + Math.sin(yaw) * Math.cos(pitch) * dist;
  const cz = S.z + Math.cos(yaw) * Math.cos(pitch) * dist;
  const cy = Math.max(S.y + 1.6 + Math.sin(pitch) * dist, groundAt(cx, cz) + 1.2);
  camera.position.lerp(camTarget.set(cx, cy, cz), Math.min(1, dt * 10));
  camera.lookAt(S.x, S.y + 1.6, S.z);
}
