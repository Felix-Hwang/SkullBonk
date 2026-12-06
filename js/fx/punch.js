let kick = 0;

export function kickFov(amount) { kick = Math.max(kick, amount); }

export function tickFovKick(dt, decay) {
  kick = kick > 0.01 ? kick * Math.exp(-decay * dt) : 0;
  return kick;
}

export function resetFovKick() { kick = 0; }
