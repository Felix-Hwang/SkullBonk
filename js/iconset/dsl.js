// Tiny polygon DSL for 32x32 faceted icons. A shape is { c: paletteKey, pts: [x, y, x, y, ...] }.
const SIZE = 32;
const flip = pts => pts.map((v, i) => (i % 2 ? v : SIZE - v));
const fixed = n => +n.toFixed(1);

export const P = (c, ...pts) => ({ c, pts });
export const Mo = (c, ...pts) => P(c, ...flip(pts));
export const M = (c, ...pts) => [P(c, ...pts), Mo(c, ...pts)];

export function ngon(cx, cy, r, n, rot = -90) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = (rot + i * 360 / n) * Math.PI / 180;
    out.push(fixed(cx + Math.cos(a) * r), fixed(cy + Math.sin(a) * r));
  }
  return out;
}

export function star(cx, cy, ro, ri, n, rot = -90) {
  const out = [];
  for (let i = 0; i < n * 2; i++) {
    const a = (rot + i * 180 / n) * Math.PI / 180, r = i % 2 ? ri : ro;
    out.push(fixed(cx + Math.cos(a) * r), fixed(cy + Math.sin(a) * r));
  }
  return out;
}

// Ring segment from angle a0 to a1 (degrees) between radii r1 (outer) and r2 (inner).
export function arc(cx, cy, r1, r2, a0, a1, steps = 8) {
  const outer = [], inner = [];
  for (let i = 0; i <= steps; i++) {
    const a = (a0 + (a1 - a0) * i / steps) * Math.PI / 180;
    outer.push(fixed(cx + Math.cos(a) * r1), fixed(cy + Math.sin(a) * r1));
    inner.unshift(fixed(cx + Math.cos(a) * r2), fixed(cy + Math.sin(a) * r2));
  }
  return [...outer, ...inner];
}

// Triangles from (cx, cy) to every edge of the outline, tinted alternately: instant low-poly facets.
export function fan(cx, cy, outline, colors) {
  const n = outline.length / 2, out = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    out.push(P(colors[i % colors.length], cx, cy, outline[i * 2], outline[i * 2 + 1], outline[j * 2], outline[j * 2 + 1]));
  }
  return out;
}

// Rotated rectangle between two points, used for bars, shafts and slashes.
export function bar(x1, y1, x2, y2, w) {
  const dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy) || 1, nx = -dy / d * w / 2, ny = dx / d * w / 2;
  return [x1 + nx, y1 + ny, x2 + nx, y2 + ny, x2 - nx, y2 - ny, x1 - nx, y1 - ny].map(fixed);
}
