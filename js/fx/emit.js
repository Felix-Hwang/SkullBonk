export const TAU = Math.PI * 2;
export const rnd = (a = 1) => (Math.random() - 0.5) * 2 * a;

export function sphereBurst(layer, x, y, z, count, speed, life, size, color, opts) {
  for (let i = 0; i < count; i++) {
    const a = Math.random() * TAU, u = Math.random() * 2 - 1, s = Math.sqrt(1 - u * u), v = speed * (0.6 + Math.random() * 0.4);
    layer.emit(x, y, z, Math.cos(a) * s * v, u * v + (opts?.up ?? 0), Math.sin(a) * s * v, life * (0.7 + Math.random() * 0.6), size, 0, color, opts);
  }
}

export function flatBurst(layer, x, y, z, count, speed, life, size, color, opts) {
  for (let i = 0; i < count; i++) {
    const a = i / count * TAU + rnd(0.15), v = speed * (0.8 + Math.random() * 0.4);
    layer.emit(x, y, z, Math.cos(a) * v, opts?.up ?? 0.3, Math.sin(a) * v, life * (0.8 + Math.random() * 0.4), size, 0, color, opts);
  }
}

// Angle `a` is 0 along +z, as Math.atan2(dx, dz) gives it.
export function fanBurst(layer, x, y, z, a, spread, count, speed, life, size, color, opts) {
  for (let i = 0; i < count; i++) {
    const ang = a + rnd(spread), v = speed * (0.6 + Math.random() * 0.4);
    layer.emit(x, y, z, Math.sin(ang) * v, rnd(1.5) + (opts?.up ?? 0), Math.cos(ang) * v, life * (0.7 + Math.random() * 0.6), size, 0, color, opts);
  }
}

export function jaggedPoints(x0, y0, z0, x1, y1, z1, segments, jitter) {
  const pts = new Float32Array(segments * 3), last = segments - 1;
  for (let i = 0; i < segments; i++) {
    const t = i / last, j = i === 0 || i === last ? 0 : jitter;
    pts[i * 3] = x0 + (x1 - x0) * t + rnd(j);
    pts[i * 3 + 1] = y0 + (y1 - y0) * t + rnd(j);
    pts[i * 3 + 2] = z0 + (z1 - z0) * t + rnd(j);
  }
  return pts;
}
