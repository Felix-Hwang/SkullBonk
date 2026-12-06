import { detectLang, setLang, t } from './i18n/index.js';
import { settings } from './settings.js';

// Loading screen: progress bar, rotating tips, and the failure states. Runs before main.js finishes importing three.js.
const $ = id => document.getElementById(id);
let tipTimer = 0, tipIndex = 0;

function showTip() {
  const tips = t('boot.tips');
  $('bootTip').textContent = tips[tipIndex++ % tips.length];
}

export function bootProgress(p) {
  window.__sbBooted = true;
  $('bootFill').style.width = Math.max(4, Math.round(p * 100)) + '%';
  $('bootText').textContent = t('boot.loading', { p: Math.round(p * 100) });
}

export function bootDone() {
  window.__sbBooted = true;
  clearInterval(tipTimer);
  $('boot').classList.add('done');
}

export function bootFail(kind) {
  window.__sbBooted = true;
  clearInterval(tipTimer);
  document.querySelectorAll('.boot-skull, .boot-bar, #bootText, #bootTip').forEach(el => el.classList.add('hidden'));
  $('bootErrorText').textContent = t(kind === 'webgl' ? 'boot.errWebgl' : 'boot.errLoad');
  $('bootError').classList.remove('hidden');
  $('bootRetry').classList.toggle('hidden', kind === 'webgl');
  $('bootRetry').onclick = () => location.reload();
}

export function hasWebGL() {
  try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; }
}

settings.lang = detectLang(settings.lang);
setLang(settings.lang);
showTip();
tipTimer = setInterval(showTip, 2800);
