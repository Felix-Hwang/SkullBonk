// Persistent progression between runs: soul shards, altar upgrades, codex of things seen.
const KEY = 'skullbonk.meta';

export const ALTAR = [
  { id: 'hp', icon: '❤️', name: '단단한 갈비', desc: lv => `시작 체력 +${lv * 10}`, max: 5, cost: 20, apply: (S, U, lv) => { S.maxHp += lv * 10; S.hp = S.maxHp; } },
  { id: 'might', icon: '💪', name: '해골의 힘', desc: lv => `피해 +${lv * 5}%`, max: 5, cost: 25, apply: (S, U, lv) => { U.might *= 1 + lv * 0.05; } },
  { id: 'speed', icon: '🦶', name: '날랜 발목', desc: lv => `이동 속도 +${lv * 3}%`, max: 5, cost: 20, apply: (S, U, lv) => { U.speed *= 1 + lv * 0.03; } },
  { id: 'magnet', icon: '🌀', name: '영혼 끌림', desc: lv => `흡수 범위 +${lv * 10}%`, max: 3, cost: 15, apply: (S, U, lv) => { U.magnet *= 1 + lv * 0.1; } },
  { id: 'reroll', icon: '🎲', name: '두 번째 기회', desc: lv => `리롤 +${lv}`, max: 3, cost: 30, apply: (S, U, lv) => { S.rerolls += lv; } },
  { id: 'luck', icon: '🍀', name: '네잎 뼈', desc: lv => `행운 +${lv}`, max: 3, cost: 40, apply: (S, U, lv) => { U.luck += lv; } },
  { id: 'pick', icon: '🗡️', name: '무기 고르기', desc: () => '시작 무기를 고를 수 있음', max: 1, cost: 60, apply: () => {} },
  { id: 'revive', icon: '✨', name: '불사의 뼈', desc: () => '판마다 1회 부활 (체력 50%)', max: 1, cost: 100, apply: (S) => { S.revives = 1; } },
];

const meta = Object.assign({ souls: 0, up: {}, codex: { m: [], i: [], w: [], e: [] }, startWeapon: 'bone' },
  JSON.parse(localStorage.getItem(KEY) || '{}'));

export const getMeta = () => meta;
export const altarLevel = id => meta.up[id] || 0;

export function saveMeta() { localStorage.setItem(KEY, JSON.stringify(meta)); }

export function buyAltar(id) {
  const a = ALTAR.find(x => x.id === id), lv = altarLevel(id), price = a.cost * (lv + 1);
  if (lv >= a.max || meta.souls < price) return false;
  meta.souls -= price;
  meta.up[id] = lv + 1;
  saveMeta();
  return true;
}

export const altarPrice = a => a.cost * (altarLevel(a.id) + 1);

export function applyMeta(S, U) {
  S.revives = 0;
  for (const a of ALTAR) { const lv = altarLevel(a.id); if (lv) a.apply(S, U, lv); }
  if (altarLevel('pick') && meta.startWeapon) S.weapons[0].id = meta.startWeapon;
}

export function soulsFor(S) {
  return Math.floor(S.kills / 25 + S.t / 20 + S.bossKills * 15 + (S.won ? 50 : 0));
}

export function bankSouls(n) { meta.souls += n; saveMeta(); }

// kind: 'm' monster, 'i' item, 'w' weapon, 'e' evolution.
export function discover(kind, id) {
  const list = meta.codex[kind];
  if (list.includes(id)) return;
  list.push(id);
  saveMeta();
}
