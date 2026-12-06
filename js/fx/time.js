// Global time control: hit-stop freezes gameplay, slow-motion scales both gameplay and effects.
const T = { stop: 0, slowT: 0, slowScale: 1, game: 0, fx: 0 };

export function hitstop(seconds) {
  T.stop = Math.max(T.stop, seconds);
}

export function slowmo(scale, seconds) {
  if (T.slowT > 0 && T.slowScale < scale) return;
  T.slowScale = scale;
  T.slowT = seconds;
}

export function resetTime() {
  T.stop = 0; T.slowT = 0; T.slowScale = 1;
}

// Advances the clocks by real time; returns { game, fx } scaled deltas.
export function tickTime(realDt) {
  let scale = 1;
  if (T.slowT > 0) { T.slowT -= realDt; scale = T.slowScale; }
  T.fx = realDt * scale;
  if (T.stop > 0) { T.stop -= realDt; T.game = 0; } else T.game = realDt * scale;
  return T;
}
