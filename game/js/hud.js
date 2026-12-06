import { t } from './i18n/index.js';

export const $ = id => document.getElementById(id);

export function fmt(t) {
  t = Math.floor(t);
  return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
}

let shownLvl = 0;
export function updateHud(S) {
  $('xpfill').style.width = Math.min(100, S.xp / S.next * 100) + '%';
  if (S.lvl !== shownLvl) {
    $('lvl').textContent = t('hud.lv', { n: S.lvl });
    if (shownLvl) pulse($('lvl'), 'pop');
    shownLvl = S.lvl;
  }
  $('hpfill').style.width = Math.max(0, S.hp / S.maxHp * 100) + '%';
  $('hptext').textContent = Math.max(0, Math.ceil(S.hp)) + ' / ' + S.maxHp + (S.shield > 0 ? ' 🛡️' : '');
  $('timer').textContent = fmt(S.t);
  $('timer').classList.toggle('final', S.t >= 570 && S.t < 600);
  $('killCount').textContent = S.kills;
}

export function refreshHudText(S) { shownLvl = 0; updateHud(S); }

// Restarts a CSS animation by toggling its class.
export function pulse(el, cls) {
  el.classList.remove(cls);
  void el.offsetWidth;
  el.classList.add(cls);
}

let bannerT = 0;
export function showBanner(text, big = false) {
  const b = $('banner');
  b.textContent = text;
  b.classList.toggle('big', big);
  b.style.display = 'block';
  pulse(b, 'pop');
  bannerT = big ? 2.4 : 2;
}
export function tickBanner(dt) {
  if (bannerT > 0 && (bannerT -= dt) <= 0) $('banner').style.display = 'none';
}

export function showBossBar(name) { $('bossname').textContent = name; $('boss').style.display = 'block'; }
export function hideBossBar() { $('boss').style.display = 'none'; }
export function setBossHp(frac) { $('bossfill').style.width = Math.max(0, frac * 100) + '%'; }

let xpFlashCool = 0;
export function flashXp(dt) {
  if ((xpFlashCool -= dt) > 0) return;
  xpFlashCool = 0.12;
  pulse($('xpbar'), 'flash');
}

export function updateCombo(S, dt) {
  const el = $('combo');
  if (S.comboT > 0 && (S.comboT -= dt) <= 0) S.combo = 0;
  if (S.combo < 5) { el.style.display = 'none'; return; }
  el.style.display = 'block';
  el.style.opacity = Math.min(1, S.comboT * 1.5);
}

export function bumpCombo(S) {
  S.combo++;
  S.comboT = 2;
  S.bestCombo = Math.max(S.bestCombo, S.combo);
  if (S.combo < 5) return;
  const el = $('combo');
  el.innerHTML = `<span class="n">×${S.combo}</span> ${t('hud.combo')}`;
  el.style.fontSize = Math.min(44, 20 + Math.log2(S.combo) * 3) + 'px';
  pulse(el, 'bump');
}
