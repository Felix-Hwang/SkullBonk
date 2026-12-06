import { $, pulse } from './hud.js';
import { ITEM_BY_ID, RARITY } from './items.js';
import { MAX_SLOTS, WEAPON_BY_ID } from './weapons/index.js';

function weaponSlot(w) {
  const def = WEAPON_BY_ID[w.id];
  return `<div class="slot w${w.evo ? ' evo' : ''}" title="${w.evo ? def.evo.name : def.name}"><span class="emoji">${def.icon}</span><b>${w.evo ? '★' : w.lv}</b></div>`;
}

function itemSlot(id, count) {
  const it = ITEM_BY_ID[id];
  return `<div class="slot" style="--rc:${RARITY[it.rarity].color}" title="${it.name}"><span class="emoji">${it.icon}</span>${count > 1 ? `<b>${count}</b>` : ''}</div>`;
}

// Bottom bar: weapon slots (empty ones shown as outlines), then stacked items.
export function renderInventory(S) {
  const weapons = S.weapons.map(weaponSlot).join('') + '<div class="slot empty"></div>'.repeat(Math.max(0, MAX_SLOTS - S.weapons.length));
  const items = Object.entries(S.items).map(([id, n]) => itemSlot(id, n)).join('');
  $('inv').innerHTML = `<div class="group">${weapons}</div><div class="sep"></div><div class="group items">${items}</div>`;
  pulse($('inv'), 'pop');
}
