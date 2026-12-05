import { S, U } from './state.js';
import { $ } from './hud.js';

const POOL = [
  { t: '단단한 뼈', d: '뼈 던지기 피해 +30%', ok: () => true, f: () => { U.dmg *= 1.3; } },
  { t: '빠른 손목', d: '던지기 속도 +20%', ok: () => U.rate < 4, f: () => { U.rate *= 1.2; } },
  { t: '갈비뼈 추가', d: '한 번에 던지는 뼈 +1', ok: () => U.count < 8, f: () => { U.count++; } },
  { t: '날카로운 뼈', d: '뼈가 적 1명을 더 관통', ok: () => U.pierce < 5, f: () => { U.pierce++; } },
  { t: '가벼운 발', d: '이동 속도 +12%', ok: () => U.speed < 12, f: () => { U.speed *= 1.12; } },
  { t: '튼튼한 골반', d: '최대 체력 +25, 체력 회복', ok: () => true, f: () => { S.maxHp += 25; S.hp = S.maxHp; } },
  { t: '영혼 자석', d: '경험치 흡수 범위 +40%', ok: () => U.magnet < 12, f: () => { U.magnet *= 1.4; } },
  { t: '지면 강타', d: () => U.wave ? '충격파 범위와 피해 증가' : '3초마다 주변에 충격파', isNew: () => !U.wave, ok: () => U.wave < 5, f: () => { U.wave++; } },
  { t: '수호 해골', d: () => U.orbs ? '회전 해골 +1' : '몸 주위를 도는 해골 소환', isNew: () => !U.orbs, ok: () => U.orbs < 6, f: () => { U.orbs++; } },
];

function card(option, onPick) {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'card';
  const isNew = option.isNew && option.isNew();
  const desc = typeof option.d === 'function' ? option.d() : option.d;
  b.innerHTML = `<span class="tag ${isNew ? 'new' : ''}">${isNew ? 'NEW' : 'UP'}</span><span class="t">${option.t}</span><span class="d">${desc}</span>`;
  b.onclick = () => { option.f(); $('levelup').classList.add('hidden'); onPick(); };
  return b;
}

export function showLevelUp(onPick) {
  const options = POOL.filter(o => o.ok()).sort(() => Math.random() - 0.5).slice(0, 3);
  const cards = $('cards');
  cards.innerHTML = '';
  for (const o of options) cards.appendChild(card(o, onPick));
  $('levelup').classList.remove('hidden');
}
