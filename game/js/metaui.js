import { TYPES } from './enemies/types.js';
import { $ } from './hud.js';
import { ITEMS, RARITY } from './items.js';
import { ALTAR, altarLevel, altarPrice, buyAltar, getMeta, saveMeta } from './meta.js';
import { WEAPONS } from './weapons/index.js';

export function refreshSouls() {
  $('souls').textContent = `💠 ${getMeta().souls}`;
}

function renderAltar() {
  const meta = getMeta();
  refreshSouls();
  $('altarList').innerHTML = ALTAR.map(a => {
    const lv = altarLevel(a.id), maxed = lv >= a.max, price = altarPrice(a);
    return `<button type="button" class="alt${maxed ? ' max' : ''}" data-id="${a.id}" ${maxed || meta.souls < price ? 'disabled' : ''}>
      <span class="ic">${a.icon}</span><span class="t">${a.name} <i>${lv}/${a.max}</i></span>
      <span class="d">${a.desc(Math.max(1, lv + (maxed ? 0 : 1)))}</span><span class="p">${maxed ? 'MAX' : '💠 ' + price}</span></button>`;
  }).join('');
  document.querySelectorAll('#altarList .alt').forEach(b => b.onclick = () => { if (buyAltar(b.dataset.id)) renderAltar(); });
  renderWeaponPick();
}

function renderWeaponPick() {
  const meta = getMeta(), row = $('weaponPick');
  row.classList.toggle('hidden', !altarLevel('pick'));
  row.innerHTML = '<span>시작 무기</span>' + WEAPONS.map(w =>
    `<button type="button" data-id="${w.id}" class="${meta.startWeapon === w.id ? 'on' : ''}" title="${w.name}">${w.icon}</button>`).join('');
  row.querySelectorAll('button').forEach(b => b.onclick = () => { meta.startWeapon = b.dataset.id; saveMeta(); renderWeaponPick(); });
}

function codexCell(seen, icon, name, color) {
  return `<div class="cx${seen ? '' : ' unseen'}" style="--rc:${color || '#fff1d6'}" title="${seen ? name : '???'}"><span>${icon}</span><b>${seen ? name : '???'}</b></div>`;
}

function renderCodex() {
  const { codex } = getMeta();
  const mIcons = ['🟢', '🦇', '👺', '🍄', '🧌', '🧟', '👻', '👹', '🗿', '♞'];
  $('codexMonsters').innerHTML = TYPES.map((t, i) => codexCell(codex.m.includes(t.id), mIcons[i], t.name)).join('');
  $('codexWeapons').innerHTML = WEAPONS.map(w => codexCell(codex.w.includes(w.id), w.icon, w.name)).join('')
    + WEAPONS.filter(w => w.evo).map(w => codexCell(codex.e.includes(w.id), '★', w.evo.name, '#ffc54a')).join('');
  $('codexItems').innerHTML = ITEMS.map(it => codexCell(codex.i.includes(it.id), it.icon, it.name, RARITY[it.rarity].color)).join('');
  const total = TYPES.length + WEAPONS.length + WEAPONS.filter(w => w.evo).length + ITEMS.length;
  const seen = codex.m.length + codex.w.length + codex.e.length + codex.i.length;
  $('codexCount').textContent = `${seen} / ${total}`;
}

export function initMetaUi() {
  refreshSouls();
  renderWeaponPick();
  $('altarBtn').onclick = () => { renderAltar(); $('altar').classList.remove('hidden'); };
  $('altarClose').onclick = () => $('altar').classList.add('hidden');
  $('codexBtn').onclick = () => { renderCodex(); $('codex').classList.remove('hidden'); };
  $('codexClose').onclick = () => $('codex').classList.add('hidden');
}
