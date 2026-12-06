// Chest items. rarity: 0 common, 1 rare, 2 epic, 3 legendary.
export const RARITY = [
  { name: '일반', color: '#e8e0d0', fx: [1.6, 1.5, 1.3], weight: 60 },
  { name: '희귀', color: '#5fb8ff', fx: [0.5, 1.2, 2.4], weight: 28 },
  { name: '영웅', color: '#c07bff', fx: [1.4, 0.5, 2.2], weight: 10 },
  { name: '전설', color: '#ffc54a', fx: [2.2, 1.5, 0.35], weight: 2 },
];

export const ITEMS = [
  { id: 'hammer', name: '무거운 망치', icon: '🔨', rarity: 0, max: 10, desc: '피해 +15%', apply: U => { U.might *= 1.15; } },
  { id: 'hourglass', name: '급한 모래시계', icon: '⏳', rarity: 0, max: 8, desc: '공격 속도 +12%', apply: U => { U.rate *= 1.12; } },
  { id: 'fang', name: '날카로운 송곳니', icon: '🦷', rarity: 0, max: 8, desc: '치명타 확률 +8%', apply: U => { U.crit += 0.08; } },
  { id: 'charm', name: '피 묻은 부적', icon: '🩸', rarity: 1, max: 6, desc: '치명타 피해 +30%', apply: U => { U.critDmg += 0.3; } },
  { id: 'boots', name: '바람 장화', icon: '👢', rarity: 0, max: 6, desc: '이동 속도 +10%', apply: U => { U.speed *= 1.1; } },
  { id: 'magnet', name: '자석 돌', icon: '🧲', rarity: 0, max: 6, desc: '흡수 범위 +30%', apply: U => { U.magnet *= 1.3; } },
  { id: 'thickbone', name: '두꺼운 뼈', icon: '🍖', rarity: 0, max: 10, desc: '최대 체력 +20', apply: (U, S) => { S.maxHp += 20; S.hp += 20; } },
  { id: 'shield', name: '해골 방패', icon: '🛡️', rarity: 1, max: 5, desc: '받는 피해 -8%', apply: U => { U.armor = 1 - (1 - U.armor) * 0.92; } },
  { id: 'shroom', name: '재생 버섯', icon: '🍄', rarity: 1, max: 6, desc: '초당 체력 +0.5', apply: U => { U.regen += 0.5; } },
  { id: 'vamp', name: '흡혈 이빨', icon: '🧛', rarity: 1, max: 5, desc: '처치 시 1% 확률로 체력 +3', apply: U => { U.lifesteal += 0.01; } },
  { id: 'scholar', name: '학자의 두개골', icon: '📜', rarity: 0, max: 8, desc: '경험치 +15%', apply: U => { U.xpMul *= 1.15; } },
  { id: 'dice', name: '행운의 주사위', icon: '🎲', rarity: 1, max: 5, desc: '행운 +1 (상자 등급과 드롭률 증가)', apply: U => { U.luck += 1; } },
  { id: 'potion', name: '거대화 물약', icon: '🧪', rarity: 1, max: 6, desc: '범위와 투사체 크기 +15%', apply: U => { U.area *= 1.15; } },
  { id: 'arrowhead', name: '관통 화살촉', icon: '➶', rarity: 1, max: 4, desc: '관통 +1', apply: U => { U.pierce += 1; } },
  { id: 'twin', name: '쌍둥이 뼈', icon: '🦴', rarity: 2, max: 3, desc: '투사체 +1', apply: U => { U.amount += 1; } },
  { id: 'glove', name: '권투 장갑', icon: '🥊', rarity: 0, max: 5, desc: '넉백 +40%', apply: U => { U.knock *= 1.4; } },
  { id: 'cape', name: '깃털 망토', icon: '🪶', rarity: 2, max: 2, desc: '점프 +1', apply: U => { U.extraJumps += 1; } },
  { id: 'thorns', name: '가시 갑옷', icon: '🌵', rarity: 2, max: 4, desc: '부딪힌 적에게 피해 반사', apply: U => { U.thorns += 15; } },
  { id: 'boomskull', name: '폭발 해골', icon: '☠️', rarity: 3, max: 3, desc: '처치 시 10% 확률로 폭발', apply: U => { U.explodeChance += 0.1; } },
  { id: 'frost', name: '얼음 결정', icon: '❄️', rarity: 3, max: 3, desc: '타격 시 8% 확률로 1초 빙결', apply: U => { U.freezeChance += 0.08; } },
];

export const ITEM_BY_ID = Object.fromEntries(ITEMS.map(i => [i.id, i]));

// Rolls a rarity (luck shifts weight from common to the others), then an item of that rarity not yet maxed.
export function rollItem(S, luck) {
  const w = RARITY.map((r, i) => i === 0 ? Math.max(10, r.weight - luck * 8) : r.weight * (1 + luck * 0.35));
  for (let tries = 0; tries < 10; tries++) {
    let r = Math.random() * w.reduce((a, b) => a + b, 0), rarity = 0;
    while ((r -= w[rarity]) > 0) rarity++;
    const pool = ITEMS.filter(it => it.rarity === rarity && (S.items[it.id] || 0) < it.max);
    if (pool.length) return pool[Math.floor(Math.random() * pool.length)];
  }
  const any = ITEMS.filter(it => (S.items[it.id] || 0) < it.max);
  return any.length ? any[Math.floor(Math.random() * any.length)] : null;
}

export function grantItem(S, U, item) {
  S.items[item.id] = (S.items[item.id] || 0) + 1;
  item.apply(U, S);
}
