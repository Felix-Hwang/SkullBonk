import { fx } from './fx/index.js';
import { $ } from './hud.js';
import { qualityPreset, saveSettings, settings } from './settings.js';

// Start-screen toggles for shake strength and graphics quality.
export function initSettingsUi(view, isTouch) {
  const mark = () => {
    document.querySelectorAll('#settings [data-shake]').forEach(b => b.classList.toggle('on', +b.dataset.shake === settings.shake));
    const q = settings.quality ?? (isTouch ? 'low' : 'high');
    document.querySelectorAll('#settings [data-quality]').forEach(b => b.classList.toggle('on', b.dataset.quality === q));
  };
  document.querySelectorAll('#settings [data-shake]').forEach(b => b.onclick = () => {
    settings.shake = +b.dataset.shake; saveSettings(); mark();
  });
  document.querySelectorAll('#settings [data-quality]').forEach(b => b.onclick = () => {
    settings.quality = b.dataset.quality; saveSettings(); mark();
    const q = qualityPreset(isTouch);
    fx.q = q.fx;
    view.post.setBloom(q.bloom);
  });
  mark();
}
