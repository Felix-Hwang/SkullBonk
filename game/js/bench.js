import { EMAX } from './enemies/index.js';
import { TYPES } from './enemies/types.js';
import { $ } from './hud.js';
import { renderInventory } from './inventory.js';
import { grantItem, ITEMS } from './items.js';
import { MAX_LEVEL, ownedWeapon, WEAPONS } from './weapons/index.js';

// Debug panel: performance load, monster tiers, time skip, chests, items, weapons, god mode.
export function initBench({ S, U, w, view }) {
  const markOn = (attr, val) => document.querySelectorAll(`#bench [data-${attr}]`)
    .forEach(b => b.classList.toggle('on', b.dataset[attr] == val));
  const all = (sel, fn) => document.querySelectorAll(sel).forEach(fn);

  $('benchBtn').onclick = () => $('bench').classList.toggle('hidden');
  all('#bench [data-add]', b => b.onclick = () => {
    const n = +b.dataset.add;
    w.enemies.cap = Math.max(w.enemies.cap, Math.min(EMAX, w.enemies.count + n));
    markOn('cap', -1);
    for (let i = 0; i < n; i++) w.enemies.spawn(S);
  });
  all('#bench [data-cap]', b => b.onclick = () => { w.enemies.cap = +b.dataset.cap; markOn('cap', w.enemies.cap); });
  all('#bench [data-res]', b => b.onclick = () => { view.resH = +b.dataset.res; view.resize(); markOn('res', view.resH); });

  $('benchTiers').innerHTML = TYPES.map((t, i) => `<button type="button" data-tier="${i}" title="${t.name}">${i + 1}</button>`).join('');
  all('#bench [data-tier]', b => b.onclick = () => {
    for (let i = 0; i < 6; i++) w.enemies.spawn(S, S.x + 8 + Math.random() * 6, S.z + (Math.random() - 0.5) * 10, +b.dataset.tier, false);
  });
  $('benchElite').onclick = () => w.enemies.spawn(S, S.x + 8, S.z, Math.floor(Math.random() * TYPES.length), true);
  $('benchTreasure').onclick = () => w.enemies.spawnTreasure(S);
  $('benchTime').onclick = () => { S.t += 60; };
  $('benchChest').onclick = () => w.chests.drop(S.x + 3, S.z);
  $('benchItem').onclick = () => { grantItem(S, U, ITEMS[Math.floor(Math.random() * ITEMS.length)]); renderInventory(S); };
  $('benchWeapon').onclick = () => {
    const def = WEAPONS.find(d => !ownedWeapon(S, d.id));
    if (def) S.weapons.push({ id: def.id, lv: 1, evo: false });
    else S.weapons.forEach(x => { x.lv = MAX_LEVEL; });
    renderInventory(S);
  };
  $('benchXp').onclick = () => { S.xp += S.next; };
  $('godBtn').onclick = () => {
    S.god = !S.god;
    $('godBtn').textContent = 'GOD ' + (S.god ? 'ON' : 'OFF');
    $('godBtn').classList.toggle('on', S.god);
  };
  markOn('cap', w.enemies.cap);
  markOn('res', view.resH);
}
