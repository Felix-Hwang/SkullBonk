import { $, pulse } from './hud.js';
import { ITEM_BY_ID, RARITY } from './items.js';
import { WEAPON_BY_ID } from './weapons/index.js';

// Bottom bar: owned weapons (with level / evolution) and stacked items.
export function renderInventory(S) {
  const weapons = S.weapons.map(w => {
    const def = WEAPON_BY_ID[w.id];
    return `<div class="slot w${w.evo ? ' evo' : ''}" title="${w.evo ? def.evo.name : def.name}">${def.icon}<b>${w.evo ? '★' : w.lv}</b></div>`;
  }).join('');
  const items = Object.entries(S.items).map(([id, count]) => {
    const it = ITEM_BY_ID[id];
    return `<div class="slot" style="--rc:${RARITY[it.rarity].color}" title="${it.name}">${it.icon}${count > 1 ? `<b>${count}</b>` : ''}</div>`;
  }).join('');
  $('inv').innerHTML = `<div class="row">${weapons}</div><div class="row">${items}</div>`;
  pulse($('inv'), 'pop');
}
