const MAX_SLOPE = 1.0, AIR_STEP = 0.15, MIN_RISE = 0.06;

// A walker cannot gain height faster than MAX_SLOPE per metre; a jumper is only stopped by ground above their feet.
function tooSteep(map, S, x, z) {
  const rise = map.groundAt(x, z) - S.y;
  if (rise <= MIN_RISE) return false;
  return S.grounded ? rise > MAX_SLOPE * Math.hypot(x - S.x, z - S.z) + MIN_RISE : rise > AIR_STEP;
}

// Moves `pos` back onto allowed ground, sliding along the wall when one axis is still free.
export function blockSteep(map, S, pos) {
  if (!tooSteep(map, S, pos.x, pos.z)) return;
  if (!tooSteep(map, S, pos.x, S.z)) pos.z = S.z;
  else if (!tooSteep(map, S, S.x, pos.z)) pos.x = S.x;
  else { pos.x = S.x; pos.z = S.z; }
}
