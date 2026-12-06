import { PALETTE, SPRITES } from './iconset/index.js';

const debug = typeof location !== 'undefined' && location.search.includes('debug');
let mounted = false;

const flatten = shapes => shapes.flat(Infinity);

function symbol(id, shapes) {
  const body = flatten(shapes).map(({ c, pts }) => {
    const pairs = [];
    for (let i = 0; i < pts.length; i += 2) pairs.push(`${pts[i]},${pts[i + 1]}`);
    return `<polygon fill="${PALETTE[c]}" points="${pairs.join(' ')}"/>`;
  }).join('');
  return `<symbol id="i-${id}" viewBox="0 0 32 32">${body}</symbol>`;
}

export function mountIcons() {
  if (mounted) return;
  mounted = true;
  const sheet = document.createElement('div');
  sheet.setAttribute('aria-hidden', 'true');
  sheet.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
  sheet.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0">${Object.entries(SPRITES).map(([id, rows]) => symbol(id, rows)).join('')}</svg>`;
  document.body.prepend(sheet);
}

// size: 1 = 20px, 2 = 32px, 3 = 48px, 4 = 64px.
export function icon(id, size = 1, cls = '') {
  if (debug && !SPRITES[id]) console.warn('[icons] unknown icon', id);
  return `<svg class="i i${size}${cls ? ' ' + cls : ''}" viewBox="0 0 32 32" aria-hidden="true"><use href="#i-${id}"/></svg>`;
}

export function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(el => {
    el.innerHTML = icon(el.dataset.icon, +(el.dataset.size ?? 1));
  });
}
