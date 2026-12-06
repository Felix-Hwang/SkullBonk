// Weighted, monotonic load progress: each part reports 0..1, the total never exceeds 1 or moves backwards.
export function createProgress(weights, onProgress) {
  const parts = {};
  const sum = Object.values(weights).reduce((a, b) => a + b, 0);
  let best = 0;
  return {
    set(key, fraction) {
      parts[key] = Math.max(parts[key] ?? 0, Math.min(1, Math.max(0, fraction)));
      const total = Object.entries(weights).reduce((a, [k, w]) => a + w * (parts[k] ?? 0), 0) / sum;
      if (total > best) { best = Math.min(1, total); onProgress(best); }
    },
    finish() { best = 1; onProgress(1); },
  };
}

export const fractionOf = e => (e.total ? e.loaded / e.total : 0);
