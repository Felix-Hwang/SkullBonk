import { confirmDialog } from './confirm.js';
import { $ } from './hud.js';
import { anyOpen, closeScreen, openScreen, registerScreen, setBackFallback, setBackGuard, top } from './screens.js';
import { openSettings } from './settingsui.js';
import { openTutorial } from './tutorial.js';

let canPause = () => false;

function openPause() {
  if (canPause() && !anyOpen()) openScreen('pause');
}

function togglePause() {
  if (top() === 'pause') closeScreen('pause');
  else openPause();
}

async function abandon(onAbandon) {
  if (await confirmDialog('pause.abandonTitle', 'pause.abandonDesc')) onAbandon();
}

// Pause menu: top-bar button, ESC / P / phone back, and automatic pause when the tab loses focus.
export function initPause({ isPlaying, onAbandon }) {
  canPause = isPlaying;
  registerScreen('pause');
  $('pauseBtn').onclick = openPause;
  $('resumeBtn').onclick = () => closeScreen('pause');
  $('pauseSettings').onclick = openSettings;
  $('pauseHow').onclick = () => openTutorial();
  $('abandonBtn').onclick = () => abandon(onAbandon);
  addEventListener('keydown', e => { if (e.code === 'KeyP' && !e.repeat) togglePause(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) openPause(); });
  addEventListener('blur', openPause);
  setBackGuard(isPlaying);
  setBackFallback(() => {
    if (!canPause() || anyOpen()) return false;
    openPause();
    return true;
  });
}
