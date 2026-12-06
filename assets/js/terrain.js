// Height lookup and obstacle push-out for map.glb, driven by map.json + map_height.bin.

export async function loadMapData(metaUrl) {
  const meta = await fetch(metaUrl).then(r => r.json());
  const binUrl = new URL(meta.height.file, new URL(metaUrl, location.href));
  const heights = new Float32Array(await fetch(binUrl).then(r => r.arrayBuffer()));
  const { size, half } = meta;
  const res = size + 1;

  function groundAt(x, z) {
    const fx = Math.min(size - 0.001, Math.max(0, x + half));
    const fz = Math.min(size - 0.001, Math.max(0, z + half));
    const i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j;
    const a = heights[j * res + i], b = heights[j * res + i + 1];
    const c = heights[(j + 1) * res + i], d = heights[(j + 1) * res + i + 1];
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  }

  // Coarse grid so collision only checks nearby obstacles.
  const CELL = 8, GW = Math.ceil(size / CELL);
  const cells = Array.from({ length: GW * GW }, () => []);
  for (const o of meta.obstacles) {
    const i = Math.floor((o.x + half) / CELL), j = Math.floor((o.z + half) / CELL);
    if (i >= 0 && j >= 0 && i < GW && j < GW) cells[j * GW + i].push(o);
  }

  // Obstacles with a 'top' (cliff faces) only block things standing below that height.
  function pushOutOnce(pos, radius, y) {
    let moved = false;
    const ci = Math.floor((pos.x + half) / CELL), cj = Math.floor((pos.z + half) / CELL);
    for (let j = cj - 1; j <= cj + 1; j++) for (let i = ci - 1; i <= ci + 1; i++) {
      if (i < 0 || j < 0 || i >= GW || j >= GW) continue;
      for (const o of cells[j * GW + i]) {
        if (o.top !== undefined && y >= o.top - 0.5) continue;
        const dx = pos.x - o.x, dz = pos.z - o.z, min = o.r + radius, d2 = dx * dx + dz * dz;
        if (d2 < min * min && d2 > 1e-6) { const d = Math.sqrt(d2); pos.x = o.x + dx / d * min; pos.z = o.z + dz / d * min; moved = true; }
      }
    }
    return moved;
  }

  // Several passes so a push out of one obstacle cannot leave a position inside its neighbour.
  function pushOut(pos, radius, y = -Infinity) {
    for (let pass = 0; pass < 3 && pushOutOnce(pos, radius, y); pass++);
    const lim = meta.playableBounds;
    pos.x = Math.max(-lim, Math.min(lim, pos.x));
    pos.z = Math.max(-lim, Math.min(lim, pos.z));
    return pos;
  }

  const regions = meta.regions ?? [];
  function regionAt(x, z) {
    if (!regions.length || Math.hypot(x, z) < (meta.plazaRadius ?? 0)) return null;
    return regions.find(r => Math.sign(x || 1) === r.sx && Math.sign(z || 1) === r.sz) ?? null;
  }

  // Water surface height under (x, z), or null when the ground there is dry.
  function waterAt(x, z) {
    const level = regionAt(x, z)?.water;
    return level !== undefined && groundAt(x, z) < level ? level : null;
  }

  return { meta, groundAt, pushOut, regionAt, waterAt };
}
