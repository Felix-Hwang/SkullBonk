const SELECTOR = 'button:not(:disabled), a[href], [tabindex]:not([tabindex="-1"])';
const DIRS = { ArrowUp: { x: 0, y: -1 }, ArrowDown: { x: 0, y: 1 }, ArrowLeft: { x: -1, y: 0 }, ArrowRight: { x: 1, y: 0 } };

export const focusables = scope => [...scope.querySelectorAll(SELECTOR)].filter(el => el.getClientRects().length > 0);

export function focusInitial(scope) {
  const list = focusables(scope);
  const pick = list.find(el => el.hasAttribute('data-autofocus')) ?? list.find(el => !el.classList.contains('x')) ?? list[0];
  pick?.focus();
}

export function trapTab(e, scope) {
  const list = focusables(scope);
  const active = document.activeElement;
  if (!list.length) { e.preventDefault(); return; }
  const first = list[0], last = list.at(-1);
  if (!scope.contains(active)) { e.preventDefault(); first.focus(); }
  else if (e.shiftKey && active === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && active === last) { e.preventDefault(); first.focus(); }
}

const center = r => [r.left + r.width / 2, r.top + r.height / 2];

function nearestInDirection(list, from, dir) {
  const [cx, cy] = center(from.getBoundingClientRect());
  let best = null, bestScore = Infinity;
  for (const el of list) {
    if (el === from) continue;
    const [x, y] = center(el.getBoundingClientRect());
    const along = dir.x ? (x - cx) * dir.x : (y - cy) * dir.y;
    if (along <= 1) continue;
    const score = along + Math.abs(dir.x ? y - cy : x - cx) * 2;
    if (score < bestScore) { best = el; bestScore = score; }
  }
  return best;
}

// Arrow keys move focus to the nearest control in that direction; returns true when the key was used.
export function arrowFocus(e, scope) {
  const dir = DIRS[e.code];
  if (!dir) return false;
  e.preventDefault();
  const current = scope.contains(document.activeElement) ? document.activeElement : null;
  if (!current) focusInitial(scope);
  else nearestInDirection(focusables(scope), current, dir)?.focus();
  return true;
}
