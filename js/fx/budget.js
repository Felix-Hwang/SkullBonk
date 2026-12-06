const used = new Map();

export function resetBudgets() { used.clear(); }

const lastAt = new Map();

// True when at least `ms` real milliseconds passed since the last time this key returned true.
export function offCooldown(key, ms) {
  const now = performance.now();
  if (now - (lastAt.get(key) ?? -Infinity) < ms) return false;
  lastAt.set(key, now);
  return true;
}

// True while fewer than `cap` effects of this kind have fired this frame.
export function takeBudget(kind, cap) {
  const n = used.get(kind) ?? 0;
  if (n >= cap) return false;
  used.set(kind, n + 1);
  return true;
}
