import { TYPES } from './enemies/types.js';
import { $ } from './hud.js';
import { t } from './i18n/index.js';
import { ITEMS, RARITY } from './items.js';
import { ALTAR, altarLevel, altarPrice, buyAltar, canAfford, getMeta } from './meta.js';
import { openScreen } from './screens.js';
import { WEAPONS } from './weapons/index.js';

const EVO_COLOR = RARITY.at(-1).color;

export function codexProgress() {
  const { codex } = getMeta();
  const total = TYPES.length + WEAPONS.length + WEAPONS.filter(w => w.evo).length + ITEMS.length;
  const seen = codex.m.length + codex.w.length + codex.e.length + codex.i.length;
  return { seen, total };
}

export function refreshSouls() {
  const souls = getMeta().souls;
  $('souls').textContent = souls;
  $('altarSouls').textContent = souls;
  $('altarDot').classList.toggle('hidden', !canAfford());
  const { seen, total } = codexProgress();
  $('codexMini').textContent = `${seen}/${total}`;
}

function pips(lv, max) {
  return `<span class="lvpips">${Array.from({ length: max }, (_, i) => `<u class="${i < lv ? 'on' : ''}"></u>`).join('')}</span>`;
}

function altarCard(a, souls) {
  const lv = altarLevel(a.id), maxed = lv >= a.max, price = altarPrice(a);
  return `<button type="button" class="card alt${maxed ? ' max' : ''}" data-id="${a.id}" ${maxed || souls < price ? 'disabled' : ''}>
    <span class="ic emoji">${a.icon}</span><span class="t">${a.name}${pips(lv, a.max)}</span>
    <span class="d">${a.desc(Math.max(1, lv + (maxed ? 0 : 1)))}</span>
    <span class="p">${maxed ? t('altar.max') : '💠 ' + price}</span></button>`;
}

function renderAltar() {
  refreshSouls();
  const souls = getMeta().souls;
  $('altarList').innerHTML = ALTAR.map(a => altarCard(a, souls)).join('');
  document.querySelectorAll('#altarList .alt').forEach(b => { b.onclick = () => { if (buyAltar(b.dataset.id)) renderAltar(); }; });
}

function codexCell(seen, icon, name, color) {
  const art = icon.startsWith('<') ? icon : `<span class="emoji">${icon}</span>`;
  return `<div class="cx${seen ? '' : ' unseen'}" style="--rc:${color || 'var(--line)'}">${art}<b>${seen ? name : t('codex.unknown')}</b></div>`;
}

const portrait = id => `<img src="img/monsters/${id}.png" alt="" loading="lazy" width="256" height="256">`;

function renderCodex() {
  const { codex } = getMeta();
  $('codexMonsters').innerHTML = TYPES.map(T => codexCell(codex.m.includes(T.id), portrait(T.id), T.name)).join('');
  $('codexWeapons').innerHTML = WEAPONS.map(w => codexCell(codex.w.includes(w.id), w.icon, w.name)).join('')
    + WEAPONS.filter(w => w.evo).map(w => codexCell(codex.e.includes(w.id), '⭐', w.evo.name, EVO_COLOR)).join('');
  $('codexItems').innerHTML = ITEMS.map(it => codexCell(codex.i.includes(it.id), it.icon, it.name, RARITY[it.rarity].color)).join('');
  const { seen, total } = codexProgress();
  $('codexCount').textContent = t('ui.codexCount', { n: seen, total });
}

export function openAltar() { renderAltar(); openScreen('altar'); }
export function openCodex() { renderCodex(); openScreen('codex'); }

export function initMetaUi() {
  refreshSouls();
  $('altarBtn').onclick = openAltar;
  $('codexBtn').onclick = openCodex;
}
