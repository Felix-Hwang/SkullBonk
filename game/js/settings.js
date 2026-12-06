const KEY = 'skullbonk.settings';

const QUALITY = {
  low: { fx: 0.3, bloom: false, ambient: false },
  mid: { fx: 0.6, bloom: true, ambient: true },
  high: { fx: 1, bloom: true, ambient: true },
};

const saved = JSON.parse(localStorage.getItem(KEY) || '{}');

export const settings = {
  shake: saved.shake ?? 1,
  quality: saved.quality ?? null,
};

export function qualityPreset(isTouch) {
  return QUALITY[settings.quality ?? (isTouch ? 'low' : 'high')];
}

export function saveSettings() {
  localStorage.setItem(KEY, JSON.stringify(settings));
}
