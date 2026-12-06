import * as THREE from 'three';
import { $ } from './hud.js';
import { ITEMS } from './items.js';

// Chest reward overlay: a decelerating icon roulette that lands on the reward card.
export function showChestReward(reward, onDone) {
  const ov = $('chest'), slot = $('chestSlot'), card = $('chestCard'), btn = $('chestBtn');
  ov.classList.remove('hidden');
  card.classList.add('hidden');
  btn.classList.add('hidden');
  slot.classList.remove('done');
  slot.style.setProperty('--rc', reward.color);
  let delay = 40, elapsed = 0;

  const spin = () => {
    slot.textContent = ITEMS[Math.floor(Math.random() * ITEMS.length)].icon;
    slot.classList.remove('tick'); void slot.offsetWidth; slot.classList.add('tick');
    elapsed += delay;
    delay *= 1.13;
    if (elapsed < 1150) setTimeout(spin, delay); else reveal();
  };

  const reveal = () => {
    slot.textContent = reward.icon;
    slot.classList.add('done');
    $('chestRarity').textContent = reward.kind === 'evo' ? '진화!' : reward.rarityName;
    $('chestRarity').style.color = reward.color;
    $('chestName').textContent = reward.name;
    $('chestDesc').textContent = reward.desc;
    card.style.setProperty('--rc', reward.color);
    card.classList.remove('hidden');
    btn.classList.remove('hidden');
    btn.focus();
  };

  // One claim per chest: a double click or Enter repeat must not apply the reward twice.
  btn.onclick = () => { btn.onclick = null; btn.classList.add('hidden'); ov.classList.add('hidden'); onDone(); };
  spin();
}

// Arrows at the screen edge pointing at chests that are off screen.
const arrows = [];
const tmp = new THREE.Vector3();
export function updateChestArrows(chests, camera) {
  const box = $('arrows');
  while (arrows.length < chests.length) {
    const el = document.createElement('div');
    el.className = 'arrow';
    el.textContent = '▲';
    box.appendChild(el);
    arrows.push(el);
  }
  arrows.forEach((el, i) => {
    const c = chests[i];
    if (!c || !c.landed) { el.style.display = 'none'; return; }
    tmp.set(c.x, c.y + 1, c.z).project(camera);
    const behind = tmp.z > 1;
    let x = behind ? -tmp.x : tmp.x, y = behind ? -tmp.y : tmp.y;
    if (!behind && Math.abs(x) < 0.95 && Math.abs(y) < 0.9) { el.style.display = 'none'; return; }
    const m = Math.max(Math.abs(x) / 0.92, Math.abs(y) / 0.85);
    x /= m; y /= m;
    el.style.display = 'block';
    el.style.left = ((x + 1) / 2 * innerWidth) + 'px';
    el.style.top = ((1 - y) / 2 * innerHeight) + 'px';
    el.style.transform = `translate(-50%,-50%) rotate(${Math.atan2(x, y)}rad)`;
  });
}
