import { $ } from '../hud.js';
import { initBench } from './bench.js';

const MARKUP = `
<button id="benchBtn" class="chip" type="button">BENCH</button>
<div id="bench" class="panel hidden">
  <div class="lab">Monster tier</div>
  <div class="row" id="benchTiers"></div>
  <div class="row"><button type="button" id="benchElite">Elite</button><button type="button" id="benchTreasure">Treasure</button><button type="button" id="benchTime">+60s</button></div>
  <div class="row"><button type="button" id="benchChest">Chest</button><button type="button" id="benchItem">Item</button><button type="button" id="benchWeapon">Weapon</button><button type="button" id="benchXp">LV+</button></div>
  <div class="lab">Add enemies</div>
  <div class="row"><button type="button" data-add="100">+100</button><button type="button" data-add="500">+500</button><button type="button" data-add="1000">+1000</button></div>
  <div class="lab">Enemy cap</div>
  <div class="row"><button type="button" data-cap="400">400</button><button type="button" data-cap="1000">1000</button><button type="button" data-cap="3000">3000</button></div>
  <div class="lab">Render height (px)</div>
  <div class="row"><button type="button" data-res="240">240</button><button type="button" data-res="540">540</button><button type="button" data-res="720">720</button><button type="button" data-res="9999">MAX</button></div>
  <div class="row"><button type="button" id="godBtn">GOD OFF</button></div>
</div>`;

function loadStyles() {
  return new Promise(resolve => {
    const link = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: new URL('../../css/debug.css', import.meta.url).href });
    link.onload = link.onerror = resolve;
    document.head.append(link);
  });
}

function createStats(el, { S, w, view }) {
  let acc = 0, frames = 0, ms = 0;
  return (dt, work) => {
    acc += dt; frames++; ms = ms * 0.9 + work * 0.1;
    if (acc < 0.5) return;
    const { width, height } = view.renderer.domElement;
    el.innerHTML = `FPS ${Math.round(frames / acc)}<br>CPU+GPU ${ms.toFixed(1)}ms<br>ENEMY ${w.enemies.count}/${w.enemies.cap}<br>KILL ${S.kills}<br>RES ${width}x${height}`;
    acc = 0; frames = 0;
  };
}

// Dev tools, loaded only for ?debug: bench panel, frame stats and window.__sb.
export async function initDebug(ctx) {
  await loadStyles();
  document.body.insertAdjacentHTML('beforeend', MARKUP);
  const statsEl = Object.assign(document.createElement('div'), { id: 'stats' });
  $('hud').append(statsEl);
  initBench(ctx);
  window.__sb = { S: ctx.S, U: ctx.U, w: ctx.w, view: ctx.view, step: ctx.step };
  return { stats: createStats(statsEl, ctx) };
}
