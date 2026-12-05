import { $ } from './hud.js';
import { EMAX } from './enemies.js';

// Debug panel for performance tests: extra enemies, enemy cap, render height, god mode.
export function initBench({ S, enemies, view }) {
  const markOn = (attr, val) => document.querySelectorAll(`#bench [data-${attr}]`)
    .forEach(b => b.classList.toggle('on', b.dataset[attr] == val));

  $('benchBtn').onclick = () => $('bench').classList.toggle('hidden');
  document.querySelectorAll('#bench [data-add]').forEach(b => b.onclick = () => {
    const n = +b.dataset.add;
    enemies.cap = Math.max(enemies.cap, Math.min(EMAX, enemies.count + n));
    markOn('cap', -1);
    for (let i = 0; i < n; i++) enemies.spawn(S, undefined, undefined, 0);
  });
  document.querySelectorAll('#bench [data-cap]').forEach(b => b.onclick = () => {
    enemies.cap = +b.dataset.cap;
    markOn('cap', enemies.cap);
  });
  document.querySelectorAll('#bench [data-res]').forEach(b => b.onclick = () => {
    view.resH = +b.dataset.res;
    view.resize();
    markOn('res', view.resH);
  });
  $('godBtn').onclick = () => {
    S.god = !S.god;
    $('godBtn').textContent = '무적 ' + (S.god ? 'ON' : 'OFF');
    $('godBtn').classList.toggle('on', S.god);
  };
  markOn('cap', enemies.cap);
  markOn('res', view.resH);
}
