import { $ } from './hud.js';
import { t } from './i18n/index.js';
import { closeScreen, openScreen, registerScreen } from './screens.js';

let resolveOpen = null;

registerScreen('confirm', { onClose: () => { resolveOpen?.(false); resolveOpen = null; } });

// Yes/no dialog; closing it any other way (ESC, back) counts as "no".
export function confirmDialog(titleKey, descKey) {
  $('confirmTitle').textContent = t(titleKey);
  $('confirmDesc').textContent = t(descKey);
  openScreen('confirm');
  return new Promise(resolve => {
    resolveOpen = resolve;
    $('confirmYes').onclick = () => { resolveOpen = null; closeScreen('confirm'); resolve(true); };
    $('confirmNo').onclick = () => closeScreen('confirm');
  });
}
