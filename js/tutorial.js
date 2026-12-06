import { $ } from './hud.js';
import { t } from './i18n/index.js';
import { isTouch } from './input.js';
import { closeScreen, openScreen, registerScreen } from './screens.js';
import { saveSettings, settings } from './settings.js';

const ROWS = [['move', 'moveKeys', 'moveTouch'], ['cam', 'camKeys', 'camTouch'], ['jump', 'jumpKeys', 'jumpTouch'], ['pause', 'pauseKeys', 'pauseTouch']];
let onDone = null;

registerScreen('tutorial', { onClose: () => { const fn = onDone; onDone = null; fn?.(); } });

function renderKeys() {
  $('tutKeys').innerHTML = ROWS.map(([label, keys, touch]) =>
    `<b>${t('tutorial.' + label)}</b><span>${t('tutorial.' + (isTouch ? touch : keys))}</span>`).join('');
}

// Shows the how-to-play card; `then` runs after it is dismissed.
export function openTutorial(then) {
  onDone = typeof then === 'function' ? then : null;
  renderKeys();
  openScreen('tutorial');
}

export function needsTutorial() { return !settings.seenTutorial; }

export function initTutorial() {
  $('tutorialOk').onclick = () => {
    settings.seenTutorial = true;
    saveSettings();
    closeScreen('tutorial');
  };
  addEventListener('langchange', renderKeys);
}
