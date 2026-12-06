import { confirmDialog } from './confirm.js';
import { fx } from './fx/index.js';
import { $ } from './hud.js';
import { LANGS, setLang, t } from './i18n/index.js';
import { resetMeta } from './meta.js';
import { openScreen } from './screens.js';
import { qualityId, qualityPreset, saveSettings, settings } from './settings.js';
import { openTutorial } from './tutorial.js';

const BEST_KEY = 'skullbonk.best';

function markSettings(isTouch) {
  const mark = (attr, val) => document.querySelectorAll(`#settings [data-${attr}]`)
    .forEach(b => b.classList.toggle('on', b.dataset[attr] === String(val)));
  mark('shake', settings.shake);
  mark('quality', qualityId(isTouch));
  mark('lang', settings.lang);
}

export function applyQuality(view, isTouch) {
  const q = qualityPreset(isTouch);
  fx.q = q.fx;
  view.post?.setBloom(q.bloom);
  view.scale = q.res;
  view.resize();
}

function renderCredits() {
  $('creditList').innerHTML = t('credits.lines').map(line => `<li>${line}</li>`).join('');
}

async function resetProgress() {
  if (!await confirmDialog('settings.resetTitle', 'settings.resetDesc')) return;
  resetMeta();
  try { localStorage.removeItem(BEST_KEY); } catch { /* ignore */ }
  dispatchEvent(new Event('progressreset'));
}

function selectTab(name) {
  document.querySelectorAll('#settings [data-tab]').forEach(b => {
    b.classList.toggle('on', b.dataset.tab === name);
    b.setAttribute('aria-selected', b.dataset.tab === name);
  });
  document.querySelectorAll('#settings [data-panel]').forEach(p => p.classList.toggle('hidden', p.dataset.panel !== name));
}

export const openSettings = () => openScreen('settings');

// Settings modal, reachable from the title and the pause menu.
export function initSettingsUi(view, isTouch) {
  $('langSeg').innerHTML = LANGS.map(l => `<button type="button" data-lang="${l.id}">${l.label}</button>`).join('');
  const on = (sel, fn) => document.querySelectorAll(sel).forEach(b => { b.onclick = () => { fn(b); saveSettings(); markSettings(isTouch); }; });
  on('#settings [data-shake]', b => { settings.shake = +b.dataset.shake; });
  on('#settings [data-quality]', b => { settings.quality = b.dataset.quality; applyQuality(view, isTouch); });
  on('#settings [data-lang]', b => { settings.lang = b.dataset.lang; setLang(settings.lang); });
  document.querySelectorAll('#settings [data-tab]').forEach(b => { b.onclick = () => selectTab(b.dataset.tab); });
  selectTab('game');
  $('howBtn').onclick = openTutorial;
  $('creditsBtn').onclick = () => { renderCredits(); openScreen('credits'); };
  $('resetBtn').onclick = resetProgress;
  markSettings(isTouch);
  applyQuality(view, isTouch);
}
