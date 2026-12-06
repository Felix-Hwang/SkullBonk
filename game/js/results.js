import { damageBySource } from './combat.js';
import { $, fmt } from './hud.js';
import { t } from './i18n/index.js';
import { ITEM_BY_ID } from './items.js';
import { openScreen } from './screens.js';
import { WEAPON_BY_ID } from './weapons/index.js';

const BEST_KEY = 'skullbonk.best';

function loadBest() {
  try { return JSON.parse(localStorage.getItem(BEST_KEY) || 'null') ?? { t: 0, kills: 0 }; } catch { return { t: 0, kills: 0 }; }
}

function saveBest(S) {
  const best = loadBest();
  const record = S.t > best.t || S.kills > best.kills;
  if (record) {
    try { localStorage.setItem(BEST_KEY, JSON.stringify({ t: Math.max(best.t, S.t), kills: Math.max(best.kills, S.kills) })); } catch { /* ignore */ }
  }
  return record;
}

function statTiles(S, souls) {
  return [
    ['results.time', fmt(S.t)], ['results.level', S.lvl], ['results.kills', S.kills],
    ['results.combo', S.bestCombo], ['results.souls', '+' + souls, 'souls'],
  ].map(([k, v, cls]) => `<div class="${cls ?? ''}"><span>${t(k)}</span><b>${v}</b></div>`).join('');
}

function damageBars() {
  const rows = Object.entries(damageBySource).filter(([id]) => WEAPON_BY_ID[id]).sort((a, b) => b[1] - a[1]);
  const top = rows[0]?.[1] || 1;
  return rows.map(([id, dmg]) => {
    const w = WEAPON_BY_ID[id];
    return `<div class="bar"><i style="width:${dmg / top * 100}%"></i><span><span class="emoji">${w.icon}</span> ${w.name}</span><b>${Math.round(dmg).toLocaleString()}</b></div>`;
  }).join('') || '<p class="sub">—</p>';
}

// outcome: 'win' | 'lose' | 'abandon'
export function showResults(S, outcome, souls) {
  const record = saveBest(S);
  $('overTitle').textContent = t('results.' + outcome);
  $('overTitle').classList.toggle('win', outcome === 'win');
  $('overRecord').classList.toggle('hidden', !record);
  $('overStats').innerHTML = statTiles(S, souls);
  $('overDmg').innerHTML = damageBars();
  $('overItems').innerHTML = Object.entries(S.items)
    .map(([id, n]) => `<span>${ITEM_BY_ID[id].icon}${n > 1 ? `<small>×${n}</small>` : ''}</span>`).join('') || '<p class="sub">—</p>';
  $('continueBtn').classList.toggle('hidden', outcome !== 'win');
  $('overAltarBtn').classList.toggle('hidden', outcome === 'win');
  openScreen('over');
}

export function bestRecord() { return loadBest(); }
