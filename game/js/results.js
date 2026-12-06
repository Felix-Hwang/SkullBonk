import { damageBySource } from './combat.js';
import { $, fmt } from './hud.js';
import { ITEM_BY_ID } from './items.js';
import { WEAPON_BY_ID } from './weapons/index.js';

const BEST_KEY = 'skullbonk.best';

function loadBest() { return JSON.parse(localStorage.getItem(BEST_KEY) || '{"t":0,"kills":0}'); }

// Game over / victory screen: run stats, damage per weapon, items, and the personal best.
export function showResults(S, won, souls) {
  const best = loadBest();
  const record = S.t > best.t || S.kills > best.kills;
  if (record) localStorage.setItem(BEST_KEY, JSON.stringify({ t: Math.max(best.t, S.t), kills: Math.max(best.kills, S.kills) }));

  $('overTitle').textContent = won ? 'VICTORY!' : 'GAME OVER';
  $('overTitle').classList.toggle('win', won);
  $('overRecord').classList.toggle('hidden', !record);
  $('overStats').innerHTML = [
    ['생존 시간', fmt(S.t)], ['레벨', S.lvl], ['처치', S.kills], ['최고 콤보', S.bestCombo], ['영혼 조각', '+' + souls],
  ].map(([k, v]) => `<div><span>${k}</span><b>${v}</b></div>`).join('');

  const rows = Object.entries(damageBySource).filter(([id]) => WEAPON_BY_ID[id]).sort((a, b) => b[1] - a[1]);
  const top = rows[0]?.[1] || 1;
  $('overDmg').innerHTML = rows.map(([id, dmg]) => {
    const w = WEAPON_BY_ID[id];
    return `<div class="bar"><span>${w.icon} ${w.name}</span><i style="width:${dmg / top * 100}%"></i><b>${Math.round(dmg)}</b></div>`;
  }).join('');
  $('overItems').innerHTML = Object.entries(S.items).map(([id, n]) => `<span>${ITEM_BY_ID[id].icon}${n > 1 ? '×' + n : ''}</span>`).join('');
  $('continueBtn').classList.toggle('hidden', !won);
  $('over').classList.remove('hidden');
}

export function bestRecord() { return loadBest(); }
