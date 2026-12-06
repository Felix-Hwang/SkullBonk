import { PALETTE, SPRITES } from './iconset/index.js';

const debug = typeof location !== 'undefined' && location.search.includes('debug');
let mounted = false;

function pathsByColor(rows) {
  const paths = {};
  rows.forEach((row, y) => {
    for (let x = 0; x < row.length;) {
      const ch = row[x];
      let end = x;
      while (end < row.length && row[end] === ch) end++;
      if (ch !== '.') paths[ch] = (paths[ch] ?? '') + `M${x} ${y}h${end - x}v1h-${end - x}z`;
      x = end;
    }
  });
  return paths;
}

function symbol(id, rows) {
  const body = Object.entries(pathsByColor(rows)).map(([ch, d]) => `<path fill="${PALETTE[ch]}" d="${d}"/>`).join('');
  return `<symbol id="i-${id}" viewBox="0 0 16 16" shape-rendering="crispEdges">${body}</symbol>`;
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

// size: 1 = 16px, 2 = 32px, 3 = 48px; larger multiples stay crisp.
export function icon(id, size = 1, cls = '') {
  if (debug && !SPRITES[id]) console.warn('[icons] unknown icon', id);
  return `<svg class="i i${size}${cls ? ' ' + cls : ''}" viewBox="0 0 16 16" aria-hidden="true"><use href="#i-${id}"/></svg>`;
}

export function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(el => {
    el.innerHTML = icon(el.dataset.icon, +(el.dataset.size ?? 1));
  });
}
