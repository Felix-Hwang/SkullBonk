// 0 -> overshoot -> 1 over p in [0, 1]: a springy pop-in.
export const elasticOut = p => (p >= 1 ? 1 : 1 - Math.cos(p * 7.5) * Math.exp(-p * 5));

// Damped bounce after an impact: 1 at t = 0, settling to 0. Positive values squash, negative stretch.
export const wobble = t => Math.exp(-t * 6) * Math.cos(t * 18);
