import en from './en.js';
import ko from './ko.js';
import ms from './ms.js';
import zh from './zh.js';

const DICTS = { ko, en, zh, ms };
const HTML_LANG = { ko: 'ko', en: 'en', zh: 'zh-Hans', ms: 'ms' };
const SETTINGS_KEY = 'skullbonk.settings';

export const LANGS = [
  { id: 'ko', label: '한국어' },
  { id: 'en', label: 'English' },
  { id: 'zh', label: '简体中文' },
  { id: 'ms', label: 'Bahasa Melayu' },
];

let lang = 'en';
const missing = new Set();

const lookup = (dict, key) => key.split('.').reduce((o, k) => (o == null ? undefined : o[k]), dict);

function fill(text, params) {
  return text.replace(/\{(\w+)\}/g, (_, k) => (params[k] ?? ''));
}

export function t(key, params) {
  let v = lookup(DICTS[lang], key) ?? lookup(DICTS.en, key);
  if (v === undefined) {
    if (!missing.has(key)) { missing.add(key); console.warn('[i18n] missing', lang, key); }
    return key;
  }
  return params && typeof v === 'string' ? fill(v, params) : v;
}

export const getLang = () => lang;

export function detectLang(saved) {
  if (DICTS[saved]) return saved;
  const nav = (navigator.languages?.[0] || navigator.language || 'en').toLowerCase();
  if (nav.startsWith('ko')) return 'ko';
  if (nav.startsWith('zh')) return 'zh';
  if (nav.startsWith('ms') || nav.startsWith('id')) return 'ms';
  return 'en';
}

// Reads the language saved by either the game or the landing page.
export function storedLang() {
  try { return JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}').lang ?? null; } catch { return null; }
}

export function rememberLang(id) {
  try {
    const saved = JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}');
    localStorage.setItem(SETTINGS_KEY, JSON.stringify({ ...saved, lang: id }));
  } catch { /* storage unavailable: the choice lasts for this visit only */ }
}

export function applyDom(root = document) {
  root.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
  root.querySelectorAll('[data-i18n-title]').forEach(el => { el.title = t(el.dataset.i18nTitle); });
  root.querySelectorAll('[data-i18n-aria]').forEach(el => { el.setAttribute('aria-label', t(el.dataset.i18nAria)); });
}

export function setLang(id) {
  lang = DICTS[id] ? id : 'en';
  document.documentElement.lang = HTML_LANG[lang];
  applyDom();
  dispatchEvent(new Event('langchange'));
}

// Turns `fields` of a data entry into getters that read `<prefix>.<id>.<field>` in the current language.
export function localize(entry, prefix, fields = ['name', 'desc']) {
  for (const f of fields) {
    Object.defineProperty(entry, f, { get: () => t(`${prefix}.${entry.id}.${f}`), enumerable: true, configurable: true });
  }
  return entry;
}
