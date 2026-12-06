import { $ } from './hud.js';
import { S, U } from './state.js';
import { MAX_LEVEL, MAX_SLOTS, ownedWeapon, WEAPON_BY_ID, WEAPONS } from './weapons/index.js';

const STATS = [
  { id: 'might', icon: '💪', t: '단단한 뼈', d: '모든 피해 +10%', f: () => { U.might += 0.1; } },
  { id: 'rate', icon: '✋', t: '빠른 손목', d: '공격 속도 +8%', ok: () => U.rate < 3, f: () => { U.rate *= 1.08; } },
  { id: 'speed', icon: '🦶', t: '가벼운 발', d: '이동 속도 +8%', ok: () => U.speed < 12, f: () => { U.speed *= 1.08; } },
  { id: 'vital', icon: '❤️', t: '튼튼한 골반', d: '최대 체력 +20, 체력 회복', f: () => { S.maxHp += 20; S.hp = S.maxHp; } },
  { id: 'magnet', icon: '🌀', t: '영혼 자석', d: '경험치 흡수 범위 +25%', ok: () => U.magnet < 12, f: () => { U.magnet *= 1.25; } },
  { id: 'heal', icon: '🥛', t: '뼈 우유', d: '체력 50% 회복', ok: () => S.hp < S.maxHp, f: () => { S.hp = Math.min(S.maxHp, S.hp + S.maxHp * 0.5); } },
];

function candidates() {
  const list = [];
  for (const w of S.weapons) {
    const def = WEAPON_BY_ID[w.id];
    if (w.lv < MAX_LEVEL) list.push({ key: 'w:' + w.id, weight: 3, icon: def.icon, t: def.name, tag: `LV ${w.lv + 1}`,
      d: def.desc(w.lv + 1), f: () => { w.lv++; } });
  }
  if (S.weapons.length < MAX_SLOTS) for (const def of WEAPONS) {
    if (ownedWeapon(S, def.id)) continue;
    list.push({ key: 'w:' + def.id, weight: 2.5, icon: def.icon, t: def.name, tag: 'NEW', isNew: true,
      d: def.desc(1), f: () => { S.weapons.push({ id: def.id, lv: 1, evo: false }); } });
  }
  for (const s of STATS) if (!s.ok || s.ok()) list.push({ key: 's:' + s.id, weight: 1, icon: s.icon, t: s.t, tag: 'STAT', d: s.d, f: s.f });
  const open = list.filter(o => !S.banished.has(o.key));
  return open.length ? open : [{ key: 'fallback', weight: 1, icon: '💪', t: STATS[0].t, tag: 'STAT', d: STATS[0].d, f: STATS[0].f }];
}

function pick(list, n) {
  const out = [], pool = [...list];
  while (out.length < n && pool.length) {
    let r = Math.random() * pool.reduce((a, o) => a + o.weight, 0), i = 0;
    while ((r -= pool[i].weight) > 0) i++;
    out.push(pool.splice(i, 1)[0]);
  }
  return out;
}

function card(o, index, onChoose) {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'card';
  b.style.animationDelay = index * 0.07 + 's';
  b.innerHTML = `<span class="tag ${o.isNew ? 'new' : ''}">${o.tag}</span><span class="ic">${o.icon}</span><span class="t">${o.t}</span><span class="d">${o.d}</span>`;
  b.onclick = () => onChoose(o);
  return b;
}

export function showLevelUp(onPick) {
  let banishMode = false;
  const draw = () => {
    const cards = $('cards');
    cards.innerHTML = '';
    cards.classList.toggle('banish', banishMode);
    pick(candidates(), 3).forEach((o, i) => cards.appendChild(card(o, i, choose)));
    $('rerollBtn').textContent = `🎲 다시 뽑기 (${S.rerolls})`;
    $('rerollBtn').disabled = S.rerolls <= 0;
    $('banishBtn').textContent = banishMode ? '취소' : `🚫 추방 (${S.banishes})`;
    $('banishBtn').disabled = S.banishes <= 0 && !banishMode;
  };
  const choose = o => {
    if (banishMode) { S.banished.add(o.key); S.banishes--; banishMode = false; draw(); return; }
    o.f();
    $('levelup').classList.add('hidden');
    onPick();
  };
  $('rerollBtn').onclick = () => { if (S.rerolls > 0) { S.rerolls--; banishMode = false; draw(); } };
  $('banishBtn').onclick = () => { banishMode = !banishMode; draw(); };
  draw();
  $('levelup').classList.remove('hidden');
}
