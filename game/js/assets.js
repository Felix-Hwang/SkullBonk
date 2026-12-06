import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { loadVat } from '../../assets/js/vat.js';
import { loadMapData } from '../../assets/js/terrain.js';
import { TYPES } from './enemies/types.js';

const BASE = '../assets/models/';
const MODELS = { map: 'map.glb', skeleton: 'skeleton.glb', king: 'goblin_king.glb', pickups: 'pickups.glb' };

// Lambert matches the prototype's look and is much cheaper than PBR on phones.
function toLambert(root) {
  const cache = new Map();
  const convert = m => {
    if (!cache.has(m)) {
      const l = new THREE.MeshLambertMaterial({
        color: m.color, map: m.map, vertexColors: m.vertexColors, flatShading: m.flatShading,
        emissive: m.emissive, emissiveIntensity: m.emissiveIntensity,
      });
      l.name = m.name;
      cache.set(m, l);
    }
    return cache.get(m);
  };
  root.traverse(o => { if (o.isMesh) o.material = convert(o.material); });
}

// Per-monster VATs; a monster whose model has not been baked yet falls back to the goblin.
async function loadEnemyVats(loader) {
  const vats = { goblin: await loadVat(loader, BASE + 'goblin_lod_vat.glb', BASE + 'goblin_lod_vat.json') };
  const { baked } = await fetch(BASE + 'enemies.json').then(r => r.json());
  await Promise.all(TYPES.filter(t => baked.includes(t.id)).map(async t => {
    vats[t.id] = await loadVat(loader, `${BASE}enemy_${t.id}_vat.glb`, `${BASE}enemy_${t.id}_vat.json`);
  }));
  return vats;
}

export async function loadAssets(onProgress) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const loaded = {}, total = {};
  const report = () => {
    const l = Object.values(loaded).reduce((a, b) => a + b, 0);
    const t = Object.values(total).reduce((a, b) => a + b, 0);
    onProgress(t ? l / t : 0);
  };
  const load = (key, file) => loader.loadAsync(BASE + file, e => {
    loaded[key] = e.loaded;
    if (e.total) total[key] = e.total;
    report();
  });

  const entries = Object.entries(MODELS);
  const [gltfs, vats, mapData] = await Promise.all([
    Promise.all(entries.map(([k, f]) => load(k, f))),
    loadEnemyVats(loader),
    loadMapData(BASE + 'map.json'),
  ]);
  const out = { vats, mapData };
  entries.forEach(([k], i) => { toLambert(gltfs[i].scene); out[k] = gltfs[i]; });
  onProgress(1);
  return out;
}
