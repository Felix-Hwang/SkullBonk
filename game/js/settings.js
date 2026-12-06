const KEY = 'skullbonk.settings';

// res: render scale relative to the viewport's CSS size (capped by the device pixel ratio).
const QUALITY = {
  low: { fx: 0.3, bloom: false, ambient: false, cover: false, res: 0.75 },
  mid: { fx: 0.6, bloom: false, ambient: true, cover: true, res: 1 },
  high: { fx: 1, bloom: true, ambient: true, cover: true, res: 1.5 },
};

function load() {
  try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; }
}

const saved = load();

export const settings = {
  shake: saved.shake ?? 1,
  quality: saved.quality ?? null,
  lang: saved.lang ?? null,
  seenTutorial: saved.seenTutorial ?? false,
};

export const DEBUG = new URLSearchParams(location.search).has('debug');

export const qualityId = isTouch => settings.quality ?? (isTouch ? 'low' : 'high');

export function qualityPreset(isTouch) {
  return QUALITY[qualityId(isTouch)];
}

export function saveSettings() {
  try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* private mode: settings last for this visit */ }
}
