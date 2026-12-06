import { $, fmt } from './hud.js';
import { getLang, LANGS, t } from './i18n/index.js';
import { altarLevel, getMeta, saveMeta } from './meta.js';
import { refreshSouls } from './metaui.js';
import { bestRecord } from './results.js';
import { closeScreen, openScreen, registerScreen } from './screens.js';
import { openSettings } from './settingsui.js';
import { needsTutorial, openTutorial } from './tutorial.js';
import { WEAPONS } from './weapons/index.js';

function refreshTitle() {
  const best = bestRecord();
  $('bestChip').textContent = best.t > 0 ? '🏆 ' + t('ui.best', { t: fmt(best.t), k: best.kills }) : '✨ ' + t('ui.bestNone');
  $('langName').textContent = LANGS.find(l => l.id === getLang())?.label ?? '';
  refreshSouls();
}

function renderPrepare() {
  const meta = getMeta();
  $('prepareList').innerHTML = WEAPONS.map(w => `<button type="button" class="card${meta.startWeapon === w.id ? ' on' : ''}" data-id="${w.id}">
    <span class="ic emoji">${w.icon}</span><span class="t">${w.name}</span><span class="d">${w.desc(1)}</span></button>`).join('');
  $('prepareList').querySelectorAll('.card').forEach(b => {
    b.onclick = () => { meta.startWeapon = b.dataset.id; saveMeta(); renderPrepare(); };
  });
}

function openPrepare(onGo) {
  renderPrepare();
  $('prepareGo').onclick = () => { closeScreen('prepare'); onGo(); };
  openScreen('prepare');
}

// Play button: first-run how-to card, then the start-weapon pick once the altar unlocks it, then the run.
function startFlow(onStart) {
  const go = () => (altarLevel('pick') ? openPrepare(onStart) : onStart());
  if (needsTutorial()) openTutorial(go);
  else go();
}

export function showTitle() {
  refreshTitle();
  $('title').classList.remove('hidden');
}

export function hideTitle() { $('title').classList.add('hidden'); }

export function initTitle(onStart) {
  registerScreen('prepare');
  $('playBtn').onclick = () => startFlow(onStart);
  $('titleSettings').onclick = openSettings;
  $('langChip').onclick = openSettings;
  addEventListener('langchange', refreshTitle);
  addEventListener('progressreset', refreshTitle);
}
