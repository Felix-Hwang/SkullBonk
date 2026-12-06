import { arrowFocus, focusInitial, trapTab } from './focus.js';

// Modal screen stack: one place that opens, closes and orders overlays, and maps ESC / browser back to "close the top one".
const stack = [];
const defs = {};
const listeners = [];
let backFallback = () => false;
let backGuard = () => false;

export function registerScreen(id, { closable = true, onClose } = {}) {
  const el = document.getElementById(id);
  const title = el.querySelector('h2');
  if (title) { title.id ||= id + 'Title'; el.setAttribute('aria-labelledby', title.id); }
  defs[id] = { el, closable, onClose, prev: null };
}

export const top = () => stack.at(-1) ?? null;
export const isOpen = id => stack.includes(id);
export const anyOpen = () => stack.length > 0;
export const onStackChange = fn => listeners.push(fn);
export const setBackFallback = fn => { backFallback = fn; };
export const setBackGuard = fn => { backGuard = fn; };

function changed() {
  document.body.classList.toggle('modal-open', stack.length > 0);
  listeners.forEach(fn => fn(stack));
}

// A history entry lets the phone's back button close a modal instead of leaving the page.
export function armBack() {
  if (!history.state?.sb) history.pushState({ sb: 1 }, '');
}

// Re-arm after every back press while a modal or a guarded run is up, so the next press is caught too.
function onPopState() {
  back();
  if (anyOpen() || backGuard()) armBack();
}

export function openScreen(id) {
  const d = defs[id];
  if (isOpen(id)) return;
  d.prev = document.activeElement;
  stack.push(id);
  d.el.style.zIndex = 20 + stack.length;
  d.el.classList.toggle('stacked', stack.length > 1);
  d.el.classList.remove('hidden');
  if (d.closable) armBack();
  changed();
  focusInitial(d.el);
}

function restoreFocus(prev) {
  const next = top();
  if (next) focusInitial(defs[next].el);
  else if (prev?.isConnected && prev.getClientRects().length) prev.focus();
  else document.activeElement?.blur();
}

export function closeScreen(id = top()) {
  const i = stack.indexOf(id);
  if (i < 0) return;
  const wasTop = i === stack.length - 1;
  stack.splice(i, 1);
  defs[id].el.classList.add('hidden');
  defs[id].onClose?.();
  changed();
  if (wasTop) restoreFocus(defs[id].prev);
}

export function closeAll() {
  while (stack.length) closeScreen(top());
}

function back() {
  const id = top();
  if (id && defs[id].closable) {
    closeScreen(id);
    if (top() && defs[top()].closable) armBack();
    return true;
  }
  return id ? false : backFallback();
}

function onKeyDown(e) {
  if (e.code === 'Escape' && !e.repeat) { back(); return; }
  const id = top();
  if (!id) return;
  const scope = defs[id].el;
  if (e.code === 'Tab') trapTab(e, scope);
  else arrowFocus(e, scope);
}

export function initScreens() {
  addEventListener('keydown', onKeyDown);
  addEventListener('popstate', onPopState);
  document.querySelectorAll('[data-close]').forEach(b => { b.onclick = () => closeScreen(b.closest('.modal').id); });
}
